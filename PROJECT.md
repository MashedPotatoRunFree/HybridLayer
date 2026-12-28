# Project: Hybrid Layer

## Goal
Create a layer that combines paid LLM models (e.g., GPT-4o, Claude 3.5) and self-hosted models (e.g., Llama 3, Mistral) to balance cost and quality.

## Architecture Design
- **Gateway/Router:** The entry point for all requests.
- **Complexity Analyzer:** A lightweight component (can be a small local model or a rule-based engine) that assigns a complexity score to the prompt.
- **Model Registry:** Configuration of available paid and local models with their respective endpoints and cost profiles.
- **Routing Logic:**
    - Low Complexity -> Local Model (Zero Marginal Cost)
    - High Complexity -> Paid Model (High Quality)
    - Repeatable Tasks -> Local Model (Cache-heavy)
- **Context Manager:** Maintains session state to ensure continuity across model handoffs.

## Implementation Roadmap
- [x] Phase 1: Basic Router (Rule-based)
- [>] Phase 2: Complexity Scoring (Small local model or heuristic)
    - [ ] Define Gatekeeper scoring interface
    - [ ] Implement Model-based Scorer (LLM-based classification)
    - [ ] Integrate ModelScorer into Router
- [ ] Phase 3: Cost/Performance Logging
- [ ] Phase 4: Automated Feedback Loop (Refining routing rules based on quality scores)

## Current Status
- Repository initialized.
- Project context established.
- Phase 1: Initial structure created.
