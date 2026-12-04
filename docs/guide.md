# Evidence and engineering guide

## Reading the snapshot

The [registry](../data/evidence.json) is the bibliography: each record gives an ID, original title and link, named publisher, state, dimension, topic, factual paraphrase, time class, signal, retrieval date and limitation. Publication dates may be null. The 31 records are observations, not independent respondents. Government tourism pages establish local context; regional reporting documents specific events, operational announcements and attributed concerns. Reference material describes traditions, not their popularity. No measured 2027 sales, crop yields or farm prices are inferred.

Current records in this release describe November–December developments relevant to the forthcoming season. Historical includes prior festivals and older contextual market reports. Tradition has no current direction. A future arrangement is not a realized outcome. Current classification is editorial and scoped to the cited issue; “mixed” visitor-service evidence is not an assessment of the feelings of all Kerala pilgrims. Dates refer to the original reports, not a uniform festival day across all states.

**Classification rule:** count the presence, not the number, of current favourable and concerning signal types. Both → mixed; favourable only → positive; concern only → negative. Explicit current evidence of no direction can support neutral. Otherwise return insufficient evidence. No numeric confidence, state ranking or extrapolation from media counts.

## Execution path

[Contracts](../pulse/contracts.py) define the source, assessment, batch and report models. The [analysis layer](../pulse/analysis.py) owns the unique state × dimension grid, evidence digest, summaries and deterministic offline interpretation. The live path uses one LangChain invocation per state, a system prompt version identified in provenance, a state-filtered JSON user message, and native Gemini JSON-schema structured output. Factual assertions should use only the included evidence. Model-generated wording still requires human review. A mocked provider is used only in tests; it is not a public live example.

The model is explicitly configured, with a 60-second timeout and bounded SDK request attempts. No unbounded retry loop, tools, arbitrary web fetch or model switching. Key values are not report inputs. App validation rejects mismatched scopes, evidence references or labels before publication. Run ID, timestamps, requested model or null, evidence digest, prompt version and mode are recorded locally. Provider-reported token counts and retry counts are not available in these reports.

[Exports](../pulse/reports.py) are prepared in a temporary sibling directory and renamed as a unit. Verification revalidates JSON, coverage, evidence, aggregate text and deterministic exports; it hashes fixed filenames, not paths supplied by the manifest. The digest is not a signature. The [planner](../pulse/planner.py) uses sector checklists and explicit assumption-to-action rules, independent of the model.

## Reproduce and refresh

Use the README commands for the immutable example. To curate a new edition, inspect original dated sources, add distinct locally relevant observations and limitations, review time classes and change the as-of date, prompt and target period together. Rebuild the example and rerun tests. Re-running live Gemini against this release does not fetch newer evidence.

## File map

- [main.py](../main.py): CLI and verification entry point
- [dashboard.py](../dashboard.py): seven interactive workspaces
- [pulse/](../pulse/): analysis, provider, planner and reporting logic
- [data/](../data/): curated evidence
- [examples/season/](../examples/season/): validated offline bundle
- [tests/](../tests/): contract, provider-boundary and report regressions
- [workflow](../.github/workflows/verify.yml): credential-free checks on two operating systems
