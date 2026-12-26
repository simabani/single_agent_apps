from dataclasses import dataclass, field
from typing import Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext


class LogisticsDB:
    def __init__(self):
        self.shipments = {
            'SHP-4821': {
                'tenant_id': 'medsupply',
                'status': 'Delayed 6 hours at Frankfurt hub — cold-chain intact at 4°C',
                'value': 1200.0,
            },
            'SHP-4899': {
                'tenant_id': 'medsupply',
                'status': 'Delivered yesterday — 1 outer carton dented',
                'value': 80.0,
            },
            'SHP-9900': {
                'tenant_id': 'freshfoods',
                'status': 'In transit to Chicago warehouse',
                'value': 650.0,
            },
        }
        self.sla_docs = [
            {
                'id': 'SLA-01',
                'text': 'Cold-chain delay SLA: delays over 4 hours earn a 15% freight credit if temperature stayed within 2°C–8°C.',
            },
            {
                'id': 'SLA-02',
                'text': 'Temperature excursion SLA: if cold-chain exceeds 8°C for over 30 minutes, full shipment value is eligible for claim review.',
            },
            {
                'id': 'REF-01',
                'text': 'Damaged packaging refund policy: minor outer carton damage under $50 is eligible for instant credit; claims above $50 require supervisor approval.',
            },
        ]
        self.refund_ledger: list[dict] = []


@dataclass
class TenantSession:
    tenant_id: str
    company_name: str
    db: LogisticsDB = field(default_factory=LogisticsDB)


class SupportDecision(BaseModel):
    category: Literal['shipping', 'refund', 'sla', 'other']
    sources: list[str] = Field(default_factory=list, description='SLA/policy doc IDs cited, e.g. ["SLA-01"]')
    refund_status: Literal['none', 'auto_approved', 'human_approved', 'human_denied'] = 'none'
    reply: str


agent = Agent(
    'openai:gpt-4o-mini',
    deps_type=TenantSession,
    output_type=SupportDecision,
    instructions=(
        'You are the B2B Shipment, SLA & Claims Resolution Agent. '
        '1) Always look up shipments with `get_shipment_status` — never guess. '
        '2) Answer SLA or refund policy questions ONLY using `search_sla_docs` and cite exact doc IDs in `sources`. '
        '3) When the customer explicitly asks to process/issue a refund, call `request_refund` and accurately report whether it was auto-approved, supervisor-approved, or denied.'
    ),
)


@agent.instructions
def who_is_logged_in(ctx: RunContext[TenantSession]) -> str:
    return f'Authenticated customer company: {ctx.deps.company_name}.'


@agent.tool
def get_shipment_status(ctx: RunContext[TenantSession], shipment_id: str) -> str:
    """Look up live status of a shipment ID (e.g. SHP-4821) for the logged-in customer."""
    sid = shipment_id.strip().upper()
    print(f'  [tool: Tier 1 Read] get_shipment_status({sid!r}) for tenant={ctx.deps.tenant_id!r}')
    record = ctx.deps.db.shipments.get(sid)
    # SECURITY BOUNDARY: Tenant check happens in Python via ctx.deps, never trusted to the LLM!
    if not record or record['tenant_id'] != ctx.deps.tenant_id:
        return f'ACCESS DENIED or NOT FOUND: {sid} does not belong to {ctx.deps.company_name}.'
    return f"Status: {record['status']} (Declared value: ${record['value']:.2f})"


@agent.tool
def search_sla_docs(ctx: RunContext[TenantSession], query: str) -> list[dict]:
    """Search B2B SLA and refund policy documents by matching words in the query."""
    words = [w.strip('?.,!') for w in query.lower().split() if len(w) >= 3]
    print(f'  [tool: Tier 1 RAG]  search_sla_docs(query={query!r})')
    return [
        doc for doc in ctx.deps.db.sla_docs
        if any(w in doc['text'].lower() for w in words)
    ]


@agent.tool
def request_refund(
    ctx: RunContext[TenantSession],
    shipment_id: str,
    amount: float,
    reason: str,
) -> str:
    """Submit a refund request for a shipment owned by the logged-in customer."""
    sid = shipment_id.strip().upper()
    record = ctx.deps.db.shipments.get(sid)
    if not record or record['tenant_id'] != ctx.deps.tenant_id:
        return f'REJECTED: Shipment {sid} does not belong to {ctx.deps.company_name}.'

    # Tier 2: <= $50 is autonomous
    if amount <= 50.0:
        ref_id = f'REF-{len(ctx.deps.db.refund_ledger) + 101}'
        ctx.deps.db.refund_ledger.append({'id': ref_id, 'shipment': sid, 'amount': amount, 'mode': 'auto'})
        print(f'  [tool: Tier 2 Write] Auto-approved ${amount:.2f} refund ({ref_id})')
        return f'AUTO_APPROVED: Refund {ref_id} for ${amount:.2f} issued immediately.'

    # Tier 3: > $50 pauses for Human-in-the-Loop approval!
    print('\n  ╔══════════════════════════════════════════════════════════════╗')
    print('  ║  🚨 TIER-3 HUMAN-IN-THE-LOOP SUPERVISOR GATE                 ║')
    print(f'  ║  Customer: {ctx.deps.company_name:<48}║')
    print(f'  ║  Shipment: {sid} | Amount: ${amount:<10.2f}                     ║')
    print(f'  ║  Reason:   {reason[:48]:<48}║')
    print('  ╚══════════════════════════════════════════════════════════════╝')
    decision = input('  Supervisor — Approve this refund? (y/n): ').strip().lower()

    if decision == 'y':
        ref_id = f'REF-{len(ctx.deps.db.refund_ledger) + 101}'
        ctx.deps.db.refund_ledger.append({'id': ref_id, 'shipment': sid, 'amount': amount, 'mode': 'human'})
        return f'HUMAN_APPROVED: Supervisor approved refund {ref_id} for ${amount:.2f}.'
    return 'HUMAN_DENIED: Supervisor declined instant payout; escalated to Claims Review.'


db = LogisticsDB()
session = TenantSession(tenant_id='medsupply', company_name='MedSupply Co.', db=db)

print('=== B2B Shipment & Claims Agent — Lab 2: Tools, RAG & Human-in-the-Loop ===')
print('Logged in as: MedSupply Co. (owns SHP-4821 and SHP-4899; does NOT own SHP-9900)')
print('Type "quit" to exit.\n')

history = []
while True:
    msg = input('\nCustomer (MedSupply): ').strip()
    if not msg:
        continue
    if msg.lower() == 'quit':
        break

    result = agent.run_sync(msg, deps=session, message_history=history)
    history = result.all_messages()
    out = result.output

    print('\n  --- Agent Decision ---')
    print(f'  category:      {out.category}')
    print(f'  sources:       {out.sources}')
    print(f'  refund_status: {out.refund_status}')
    print(f'  reply:         {out.reply}')
    if db.refund_ledger:
        print(f'  [DB Ledger]:   {db.refund_ledger}')
