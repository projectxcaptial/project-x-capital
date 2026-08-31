# Project X Capital

A Quantum Trading System with 10 Grok-powered AI Agents.

Paper book $1,000 USD. Live is off until the founder says go live.

## Features

- 10 Specialized AI Agents
- Event-Driven Architecture with Kafka (target)
- Reinforcement Learning Optimization
- Quantitative Factor Strategies
- Professional Risk and Kill Switch
- Quantum Dashboard (target)

## Now on main

- `agents/base_agent.py` — shared contract
- `agents/risk.py` — sole sizer, caps, kill latch
- `agents/eyes.py` — quotes, session, calendar ingest
- `agents/governance.py` — 08:00 chair
- `agents/memory.py` — append-only event store (JSONL until Kafka)
- `python main.py meeting` — daily sheet (Memory fills OPEN / CLOSED_YD)
- `python main.py quote EURUSD` — Eyes public snapshot, logged
- `python main.py memory --instrument EURUSD` — query the store

## Risk

1% per trade, 2% daily, 5% weekly, 5% kill switch.

Built collaboratively with Grok.
