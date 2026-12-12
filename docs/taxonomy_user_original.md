# User taxonomy (classes and examples verbatim; boundary rules condensed, same meaning)

Class 1 — Ethics & Fairness
  Traditional ML fairness, bias, and ethics with little to no connection to
  frontier, agentic, or existential AI safety.
  Examples: demographic parity, debiasing tabular data, algorithmic fairness,
  differential privacy, copyright/data attribution, AI ethics policy,
  toxic-speech mitigation in standard settings, watermarking for provenance.

Class 2 — Truthfulness, Reliability & XAI
  Work framed around safety, reliability, or transparency whose primary purpose
  is fixing current-generation usability issues or explaining narrow ML models.
  Examples: SHAP/LIME/saliency for medical classifiers, standard hallucination
  mitigation, RAG for accuracy, clinical AI reliability, calibration, OOD
  detection for narrow tasks, deepfake detection.

Class 3 — General Capabilities
  The primary goal is improving performance, efficiency, or generalization with
  no explicit safety or alignment motivation.
  Examples: standard RLHF for helpfulness/formatting, architecture search,
  math/coding benchmarks, efficiency optimizations.

Class 4 — AI Safety (Frontier & Misalignment)
  The primary goal is understanding, interpreting, aligning, or securing highly
  capable AI systems against misalignment, loss of control, or catastrophic
  risk. This class requires a safety subdomain and a score (see below).

# CRITICAL BOUNDARY RULES

- Interpretability: the line is whether the work advances general-purpose
  understanding of how models represent knowledge, decide, plan, or can be
  steered (Class 4, even on toy models). Domain-only interpretability with no
  generalizable insight (SHAP for X-rays, saliency for audio) -> Class 2.
- Standard hallucination mitigation (RAG, self-consistency, citation
  grounding) -> Class 2. CoT faithfulness/monitoring, hidden reasoning,
  probing reasoning mechanisms, steering internal computation -> Class 4.
- Over-refusal calibration in frontier models -> Class 4 (Safeguards).
  Repairing safety degradation from fine-tuning -> Class 4 (Alignment Training).
- Sycophancy, reward hacking, reward model failure modes, biases in human
  preferences -> Class 4. Framed as limit of human feedback -> Scalable
  Oversight; training fix without that framing -> Alignment Training.
  General preference learning beyond Bradley-Terry / Nash / social choice ->
  Class 4. Standard RLHF/DPO for helpfulness -> Class 3. RLVR on
  math/coding without safety framing -> Class 3.
- Weak-to-strong generalization -> Class 4 (Scalable Oversight).
- Adversarial robustness for narrow vision models -> Class 2. For LLMs, VLMs,
  VLAs, agents (jailbreaks, prompt injection, backdoors) -> Class 4.
  Model-agnostic methods -> Class 4.
- "Alignment" meaning spatial/feature alignment is NOT AI safety alignment.

# SAFETY SUBDOMAINS (Class 4 only)
A Interpretability & Understanding: Interpretability; Monitoring
B Scalable Oversight & Value Learning: Multi-Agent Safety; Scalable Oversight
C Agent Foundations & Alignment Theory: Agent Foundations
D Threat Modeling, Elicitation & Evaluations: Scheming and Deception;
  Dangerous Capability Evals (excl. bio); Biorisk; Safeguards; Model Organisms; Control
E Capability Control & Unlearning: Alignment Training
F Robustness, Defense & Systemic Control: Red-Teaming; Adversarial Robustness
G Technical Governance & Policy: Policy and Governance; Strategy and Forecasting; AI Welfare
