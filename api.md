# Agents

Types:

```python
from giskard_hub.types import (
    Agent,
    AgentOutput,
    AgentProxyStatus,
    GenerateCompletionOutput,
    ChatMessage,
    Header,
)
```

Methods:

- <code title="post /v2/agents">client.agents.<a href="./src/giskard_hub/resources/agents.py">create</a>(\*\*<a href="src/giskard_hub/types/agent.py">params</a>) -> <a href="./src/giskard_hub/types/agent.py">Agent</a></code>
- <code title="get /v2/agents/{agent_id}">client.agents.<a href="./src/giskard_hub/resources/agents.py">retrieve</a>(agent_id) -> <a href="./src/giskard_hub/types/agent.py">Agent</a></code>
- <code title="patch /v2/agents/{agent_id}">client.agents.<a href="./src/giskard_hub/resources/agents.py">update</a>(agent_id, \*\*<a href="src/giskard_hub/types/agent.py">params</a>) -> <a href="./src/giskard_hub/types/agent.py">Agent</a></code>
- <code title="get /v2/agents">client.agents.<a href="./src/giskard_hub/resources/agents.py">list</a>(\*\*<a href="src/giskard_hub/types/agent.py">params</a>) -> List[<a href="./src/giskard_hub/types/agent.py">Agent</a>]</code>
- <code title="delete /v2/agents/{agent_id}">client.agents.<a href="./src/giskard_hub/resources/agents.py">delete</a>(agent_id) -> None</code>
- <code title="delete /v2/agents">client.agents.<a href="./src/giskard_hub/resources/agents.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/agent.py">params</a>) -> None</code>
- <code title="post /v2/agents/{agent_id}/generate-completion">client.agents.<a href="./src/giskard_hub/resources/agents.py">generate_completion</a>(agent_id, \*\*<a href="src/giskard_hub/types/agent.py">params</a>) -> <a href="./src/giskard_hub/types/agent.py">GenerateCompletionOutput</a></code>
- <code title="post /v2/agents/test-connection">client.agents.<a href="./src/giskard_hub/resources/agents.py">test_connection</a>(\*\*<a href="src/giskard_hub/types/agent.py">params</a>) -> dict</code>
- <code title="post /v2/agents/{agent_id}/autofill-description">client.agents.<a href="./src/giskard_hub/resources/agents.py">generate_description</a>(agent_id) -> str</code>
- <code title="get /v2/agents/{agent_id}/proxy-authorize">client.agents.<a href="./src/giskard_hub/resources/agents.py">proxy_authorize</a>(agent_id) -> None</code>
- <code title="get /v2/agents/{agent_id}/proxy-status">client.agents.<a href="./src/giskard_hub/resources/agents.py">proxy_status</a>(agent_id) -> <a href="./src/giskard_hub/types/agent.py">AgentProxyStatus</a></code>

# Audit

Types:

```python
from giskard_hub.types import (
    Audit,
    AuditDisplay,
    APIPaginatedMetadata,
)
```

Methods:

- <code title="post /v2/audit/search">client.audit_logs.<a href="./src/giskard_hub/resources/audit.py">search</a>(\*\*<a href="src/giskard_hub/types/audit.py">params</a>, include_metadata: bool = False) -> List[<a href="./src/giskard_hub/types/audit.py">Audit</a>] | Tuple[List[<a href="./src/giskard_hub/types/audit.py">Audit</a>], <a href="./src/giskard_hub/types/common/__init__.py">APIPaginatedMetadata</a>]</code>
- <code title="get /v2/audit/{entity_type}/{entity_id}">client.audit_logs.<a href="./src/giskard_hub/resources/audit.py">list_entities</a>(entity_id, entity_type, \*\*<a href="src/giskard_hub/types/audit.py">params</a>, include_metadata: bool = False) -> List[<a href="./src/giskard_hub/types/audit.py">AuditDisplay</a>] | Tuple[List[<a href="./src/giskard_hub/types/audit.py">AuditDisplay</a>], <a href="./src/giskard_hub/types/common/__init__.py">APIPaginatedMetadata</a>]</code>

# Checks

Types:

```python
from giskard_hub.types import (
    Check,
    CheckResult,
    AnswerRelevanceParams,
    ConformityParams,
    ContradictionParams,
    EqualsParams,
    GreaterThanEqualsParams,
    GreaterThanParams,
    GroundednessParams,
    HubConformityParams,
    HubCorrectnessParams,
    HubGroundednessParams,
    HubMetadataParams,
    JsonValidParams,
    LessThanEqualsParams,
    LessThanParams,
    LLMJudgeParams,
    NotEqualsParams,
    ReadabilityParams,
    RegexMatchingParams,
    SemanticSimilarityParams,
    StringMatchingParams,
    ToxicityParams,
)
```

Methods:

- <code title="post /v2/checks">client.checks.<a href="./src/giskard_hub/resources/checks.py">create</a>(\*\*<a href="src/giskard_hub/types/check.py">params</a>) -> <a href="./src/giskard_hub/types/check.py">Check</a></code>
- <code title="get /v2/checks/{check_id}">client.checks.<a href="./src/giskard_hub/resources/checks.py">retrieve</a>(check_id, \*\*<a href="src/giskard_hub/types/check.py">params</a>) -> <a href="./src/giskard_hub/types/check.py">Check</a></code>
- <code title="patch /v2/checks/{check_id}">client.checks.<a href="./src/giskard_hub/resources/checks.py">update</a>(check_id, \*\*<a href="src/giskard_hub/types/check.py">params</a>) -> <a href="./src/giskard_hub/types/check.py">Check</a></code>
- <code title="get /v2/checks">client.checks.<a href="./src/giskard_hub/resources/checks.py">list</a>(\*\*<a href="src/giskard_hub/types/check.py">params</a>) -> List[<a href="./src/giskard_hub/types/check.py">Check</a>]</code>
- <code title="delete /v2/checks/{check_id}">client.checks.<a href="./src/giskard_hub/resources/checks.py">delete</a>(check_id) -> None</code>
- <code title="delete /v2/checks">client.checks.<a href="./src/giskard_hub/resources/checks.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/check.py">params</a>) -> None</code>
- <code title="post /v2/checks/import">client.checks.<a href="./src/giskard_hub/resources/checks.py">upload</a>(\*\*<a href="src/giskard_hub/types/check.py">params</a>) -> List[<a href="./src/giskard_hub/types/check.py">Check</a>]</code>

# Datasets

Types:

```python
from giskard_hub.types import (
    BulkCreateDatasetScenarios,
    Dataset,
    Scenario,
    TestCase,
    TaskProgress,
    CreditEstimate,
    APIPaginatedMetadata,
)
```

Methods:

- <code title="post /v2/datasets">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">create</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/dataset.py">Dataset</a></code>
- <code title="post /v2/datasets/import">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">upload</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/dataset.py">Dataset</a></code>
- <code title="get /v2/datasets/{dataset_id}">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">retrieve</a>(dataset_id) -> <a href="./src/giskard_hub/types/dataset.py">Dataset</a></code>
- <code title="patch /v2/datasets/{dataset_id}">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">update</a>(dataset_id, \*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/dataset.py">Dataset</a></code>
- <code title="get /v2/datasets">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">list</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> List[<a href="./src/giskard_hub/types/dataset.py">Dataset</a>]</code>
- <code title="delete /v2/datasets/{dataset_id}">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">delete</a>(dataset_id) -> None</code>
- <code title="delete /v2/datasets">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> None</code>
- <code title="post /v2/datasets/generate-preset-based">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">generate_preset_based</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/dataset.py">Dataset</a></code>
- <code title="post /v2/datasets/generate-preset-based">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">generate_scenario_based</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/dataset.py">Dataset</a></code> (deprecated alias of `generate_preset_based`)
- <code title="post /v2/datasets/generate-document-based">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">generate_document_based</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/dataset.py">Dataset</a></code>
- <code title="post /v2/datasets/generate-document-based/estimate">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">estimate_document_based</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>
- <code title="post /v2/datasets/generate-preset-based/estimate">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">estimate_preset_based</a>(\*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>
- <code title="get /v2/datasets/{dataset_id}/tags">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">list_tags</a>(dataset_id) -> List[str]</code>
- <code title="post /v2/datasets/{dataset_id}/scenarios/bulk">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">bulk_create_scenarios</a>(dataset_id, \*\*<a href="src/giskard_hub/types/dataset.py">params</a>) -> <a href="./src/giskard_hub/types/dataset.py">BulkCreateDatasetScenarios</a></code>
- <code title="post /v2/datasets/{dataset_id}/scenarios/search">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">list_scenarios</a>(dataset_id) -> List[<a href="./src/giskard_hub/types/scenario.py">Scenario</a>]</code>
- <code title="post /v2/datasets/{dataset_id}/scenarios/search">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">search_scenarios</a>(dataset_id, \*\*<a href="src/giskard_hub/types/dataset.py">params</a>, include_metadata: bool = False) -> List[<a href="./src/giskard_hub/types/scenario.py">Scenario</a>] | Tuple[List[<a href="./src/giskard_hub/types/scenario.py">Scenario</a>], <a href="./src/giskard_hub/types/common/__init__.py">APIPaginatedMetadata</a>]</code>
- <code title="post /v2/datasets/{dataset_id}/scenarios/search">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">list_test_cases</a>(dataset_id) -> List[<a href="./src/giskard_hub/types/test_case.py">TestCase</a>]</code> (deprecated alias of `list_scenarios`)
- <code title="post /v2/datasets/{dataset_id}/scenarios/search">client.datasets.<a href="./src/giskard_hub/resources/datasets.py">search_test_cases</a>(dataset_id, \*\*<a href="src/giskard_hub/types/dataset.py">params</a>, include_metadata: bool = False) -> List[<a href="./src/giskard_hub/types/test_case.py">TestCase</a>] | Tuple[List[<a href="./src/giskard_hub/types/test_case.py">TestCase</a>], <a href="./src/giskard_hub/types/common/__init__.py">APIPaginatedMetadata</a>]</code> (deprecated alias of `search_scenarios`)

# Evaluations

Types:

```python
from giskard_hub.types import (
    Agent,
    AgentOutput,
    CheckResult,
    Dataset,
    DatasetSubset,
    DivergenceWarning,
    Evaluation,
    Metric,
    MinimalAgent,
    OutputAnnotation,
    CreditEstimate,
)
```

Methods:

- <code title="post /v2/evaluations">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">create</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/evaluation.py">Evaluation</a></code>
- <code title="get /v2/evaluations/{evaluation_id}">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">retrieve</a>(evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/evaluation.py">Evaluation</a></code>
- <code title="patch /v2/evaluations/{evaluation_id}">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">update</a>(evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/evaluation.py">Evaluation</a></code>
- <code title="get /v2/evaluations">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">list</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> List[<a href="./src/giskard_hub/types/evaluation.py">Evaluation</a>]</code>
- <code title="delete /v2/evaluations/{evaluation_id}">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">delete</a>(evaluation_id) -> None</code>
- <code title="delete /v2/evaluations">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> None</code>
- <code title="post /v2/evaluations/create-local">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">create_local</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/evaluation.py">Evaluation</a></code>
- <code title="post /v2/evaluations/upload">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">upload</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/evaluation.py">Evaluation</a></code>
- <code title="post /v2/evaluations/{evaluation_id}/rerun-errored-results">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">rerun_errored_results</a>(evaluation_id) -> <a href="./src/giskard_hub/types/evaluation.py">Evaluation</a></code>
- <code title="post /v2/evaluations/estimate">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">estimate</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>
- <code title="post /v2/evaluations/run-interaction-checks">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">run_single</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> List[<a href="./src/giskard_hub/types/check.py">CheckResult</a>]</code>
- <code title="post /v2/evaluations/run-interaction-checks/estimate">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">estimate_run_interaction_checks</a>(\*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>
- <code title="post /v2/evaluations/{evaluation_id}/rerun-errored-results/estimate">client.evaluations.<a href="./src/giskard_hub/resources/evaluations/evaluations.py">estimate_rerun_errored_results</a>(evaluation_id) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>

## Helpers

The `helpers` resource exposes convenience methods for common workflows such as running evaluations and waiting for completion.

Types:

```python
from giskard_hub.resources.helpers import (
    HelpersResource,
    AsyncHelpersResource,
)
from giskard_hub.types import (
    Evaluation,
    ChatMessage,
)
```

Methods:

- `client.helpers.wait_for_completion(entity, *, poll_interval=5.0, max_retries=360, running_states={"running"}, error_states={"error"}, raise_on_error=True) -> TStateful`
  Waits until a task-like entity (such as an evaluation) leaves a running state or reaches an error state.

- `client.helpers.evaluate(agent, *, dataset, project=None, name=None, tags=None) -> Evaluation`
  Run an evaluation for a given agent over a dataset. The `agent` can be:
  - a remote agent identifier (`str` or `Agent`), which creates a regular evaluation, or
  - a local Python callable with signature `(messages: list[ChatMessage]) -> AgentReturn`, which creates a local evaluation and submits outputs on your behalf.

- `client.helpers.print_metrics(entity) -> None`
  Print metrics for an evaluation or scan result to the console. For an evaluation, displays a table of metric names, success rates, and pass/fail/error/skipped counts. For a scan result, displays probe categories, names, severity, and issue/attack counts.

For asynchronous usage, use the corresponding methods on `async_client.helpers` (for example, `await async_client.helpers.evaluate(...)`).

## Results

Types:

```python
from giskard_hub.types.evaluation import (
    FailureCategory,
    TaskState,
    ScenarioEvaluation,
    Id,
)
from giskard_hub.types import (
    Scenario,
    CreditEstimate,
    APIPaginatedMetadata,
)
```

Methods:

- <code title="get /v2/evaluations/{evaluation_id}/results/{result_id}">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">retrieve</a>(result_id, \*, evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/evaluation.py">ScenarioEvaluation</a></code>
- <code title="patch /v2/evaluations/{evaluation_id}/results/{result_id}">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">update</a>(result_id, \*, evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/common/__init__.py">Id</a></code>
- <code title="post /v2/evaluations/{evaluation_id}/results/search">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">list</a>(evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> List[<a href="./src/giskard_hub/types/evaluation.py">ScenarioEvaluation</a>]</code>
- <code title="post /v2/evaluations/{evaluation_id}/results/{result_id}/rerun-scenario">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">rerun_scenario</a>(result_id, \*, evaluation_id) -> <a href="./src/giskard_hub/types/common/__init__.py">Id</a></code>
- <code title="post /v2/evaluations/{evaluation_id}/results/{result_id}/rerun-scenario/estimate">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">estimate_rerun_scenario</a>(result_id, \*, evaluation_id) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>
- <code title="post /v2/evaluations/{evaluation_id}/results/{result_id}/rerun-scenario">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">rerun_test_case</a>(result_id, \*, evaluation_id) -> <a href="./src/giskard_hub/types/common/__init__.py">Id</a></code> (deprecated alias of `rerun_scenario`)
- <code title="post /v2/evaluations/{evaluation_id}/results/{result_id}/submit-local-output">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">submit_local_output</a>(result_id, \*, evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/common/__init__.py">Id</a></code>
- <code title="post /v2/evaluations/{evaluation_id}/results/search">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">search</a>(evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>, include_metadata: bool = False) -> List[<a href="./src/giskard_hub/types/evaluation.py">ScenarioEvaluation</a>] | Tuple[List[<a href="./src/giskard_hub/types/evaluation.py">ScenarioEvaluation</a>], <a href="./src/giskard_hub/types/common/__init__.py">APIPaginatedMetadata</a>]</code>
- <code title="patch /v2/evaluations/{evaluation_id}/results/{result_id}/visibility">client.evaluations.results.<a href="./src/giskard_hub/resources/evaluations/results.py">update_visibility</a>(result_id, \*, evaluation_id, \*\*<a href="src/giskard_hub/types/evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/common/__init__.py">Id</a></code>

# KnowledgeBases

Types:

```python
from giskard_hub.types import (
    KnowledgeBase,
    KnowledgeBaseDocumentRow,
    KnowledgeBaseDocumentDetail,
    APIPaginatedMetadata,
    CreditEstimate,
)
```

Methods:

- <code title="post /v2/knowledge-bases">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">create</a>(\*\*<a href="src/giskard_hub/types/knowledge_base.py">params</a>) -> <a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBase</a></code>
- <code title="post /v2/knowledge-bases/from-documents">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">create_from_documents</a>(\*\*<a href="src/giskard_hub/types/knowledge_base.py">params</a>) -> <a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBase</a></code>
- <code title="post /v2/knowledge-bases/estimate">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">estimate</a>() -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>
- <code title="get /v2/knowledge-bases/{knowledge_base_id}">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">retrieve</a>(knowledge_base_id) -> <a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBase</a></code>
- <code title="patch /v2/knowledge-bases/{knowledge_base_id}">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">update</a>(knowledge_base_id, \*\*<a href="src/giskard_hub/types/knowledge_base.py">params</a>) -> <a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBase</a></code>
- <code title="get /v2/knowledge-bases">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">list</a>(\*\*<a href="src/giskard_hub/types/knowledge_base.py">params</a>) -> List[<a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBase</a>]</code>
- <code title="delete /v2/knowledge-bases/{knowledge_base_id}">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">delete</a>(knowledge_base_id) -> None</code>
- <code title="delete /v2/knowledge-bases">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/knowledge_base.py">params</a>) -> None</code>
- <code title="post /v2/knowledge-bases/{knowledge_base_id}/documents/search">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">search_documents</a>(knowledge_base_id, \*\*<a href="src/giskard_hub/types/knowledge_base.py">params</a>, include_metadata: bool = False) -> List[<a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBaseDocumentRow</a>] | Tuple[List[<a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBaseDocumentRow</a>], <a href="./src/giskard_hub/types/common/__init__.py">APIPaginatedMetadata</a>]</code>
- <code title="get /v2/knowledge-bases/{knowledge_base_id}/documents/{document_id}">client.knowledge_bases.<a href="./src/giskard_hub/resources/knowledge_bases.py">retrieve_document</a>(knowledge_base_id, document_id) -> <a href="./src/giskard_hub/types/knowledge_base.py">KnowledgeBaseDocumentDetail</a></code>

# Projects

Types:

```python
from giskard_hub.types import (
    Project,
)
```

Methods:

- <code title="post /v2/projects">client.projects.<a href="./src/giskard_hub/resources/projects/projects.py">create</a>(\*\*<a href="src/giskard_hub/types/project.py">params</a>) -> <a href="./src/giskard_hub/types/project.py">Project</a></code>
- <code title="get /v2/projects/{project_id}">client.projects.<a href="./src/giskard_hub/resources/projects/projects.py">retrieve</a>(project_id) -> <a href="./src/giskard_hub/types/project.py">Project</a></code>
- <code title="patch /v2/projects/{project_id}">client.projects.<a href="./src/giskard_hub/resources/projects/projects.py">update</a>(project_id, \*\*<a href="src/giskard_hub/types/project.py">params</a>) -> <a href="./src/giskard_hub/types/project.py">Project</a></code>
- <code title="get /v2/projects">client.projects.<a href="./src/giskard_hub/resources/projects/projects.py">list</a>() -> List[<a href="./src/giskard_hub/types/project.py">Project</a>]</code>
- <code title="delete /v2/projects/{project_id}">client.projects.<a href="./src/giskard_hub/resources/projects/projects.py">delete</a>(project_id) -> None</code>
- <code title="delete /v2/projects">client.projects.<a href="./src/giskard_hub/resources/projects/projects.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/project.py">params</a>) -> None</code>

## Prompt Presets

Types:

```python
from giskard_hub.types import (
    PromptPreset,
    PromptPresetPreview,
)
```

Methods:

- <code title="post /v2/projects/{project_id}/prompt-presets">client.projects.prompt_presets.<a href="./src/giskard_hub/resources/projects/prompt_presets.py">create</a>(project_id, \*\*<a href="src/giskard_hub/types/prompt_preset.py">params</a>) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a></code>
- <code title="get /v2/projects/{project_id}/prompt-presets/{prompt_preset_id}">client.projects.prompt_presets.<a href="./src/giskard_hub/resources/projects/prompt_presets.py">retrieve</a>(prompt_preset_id, \*, project_id) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a></code>
- <code title="patch /v2/projects/{project_id}/prompt-presets/{prompt_preset_id}">client.projects.prompt_presets.<a href="./src/giskard_hub/resources/projects/prompt_presets.py">update</a>(prompt_preset_id, \*, project_id, \*\*<a href="src/giskard_hub/types/prompt_preset.py">params</a>) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a></code>
- <code title="get /v2/projects/{project_id}/prompt-presets">client.projects.prompt_presets.<a href="./src/giskard_hub/resources/projects/prompt_presets.py">list</a>(project_id) -> List[<a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a>]</code>
- <code title="delete /v2/projects/{project_id}/prompt-presets/{prompt_preset_id}">client.projects.prompt_presets.<a href="./src/giskard_hub/resources/projects/prompt_presets.py">delete</a>(prompt_preset_id, \*, project_id) -> None</code>
- <code title="post /v2/projects/{project_id}/prompt-presets/preview">client.projects.prompt_presets.<a href="./src/giskard_hub/resources/projects/prompt_presets.py">preview</a>(project_id, \*\*<a href="src/giskard_hub/types/prompt_preset.py">params</a>) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPresetPreview</a></code>

## Scenarios (deprecated)

`client.projects.scenarios` is a deprecated alias of `client.projects.prompt_presets`. It calls the `/prompt-presets` endpoints and emits a `DeprecationWarning` on every method call. The methods use the `PromptPreset` types (`types.Scenario` now names the dataset item; the preset-type aliases from the first 3.2 betas are removed).

Types:

```python
from giskard_hub.types import (
    PromptPreset,
    PromptPresetPreview,
)
```

Methods:

- <code title="post /v2/projects/{project_id}/prompt-presets">client.projects.scenarios.<a href="./src/giskard_hub/resources/projects/scenarios.py">create</a>(project_id, \*\*<a href="src/giskard_hub/types/prompt_preset.py">params</a>) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a></code>
- <code title="get /v2/projects/{project_id}/prompt-presets/{scenario_id}">client.projects.scenarios.<a href="./src/giskard_hub/resources/projects/scenarios.py">retrieve</a>(scenario_id, \*, project_id) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a></code>
- <code title="patch /v2/projects/{project_id}/prompt-presets/{scenario_id}">client.projects.scenarios.<a href="./src/giskard_hub/resources/projects/scenarios.py">update</a>(scenario_id, \*, project_id, \*\*<a href="src/giskard_hub/types/prompt_preset.py">params</a>) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a></code>
- <code title="get /v2/projects/{project_id}/prompt-presets">client.projects.scenarios.<a href="./src/giskard_hub/resources/projects/scenarios.py">list</a>(project_id) -> List[<a href="./src/giskard_hub/types/prompt_preset.py">PromptPreset</a>]</code>
- <code title="delete /v2/projects/{project_id}/prompt-presets/{scenario_id}">client.projects.scenarios.<a href="./src/giskard_hub/resources/projects/scenarios.py">delete</a>(scenario_id, \*, project_id) -> None</code>
- <code title="post /v2/projects/{project_id}/prompt-presets/preview">client.projects.scenarios.<a href="./src/giskard_hub/resources/projects/scenarios.py">preview</a>(project_id, \*\*<a href="src/giskard_hub/types/prompt_preset.py">params</a>) -> <a href="./src/giskard_hub/types/prompt_preset.py">PromptPresetPreview</a></code>

# Scans

Types:

```python
from giskard_hub.types import (
    Agent,
    AgentReference,
    KnowledgeBase,
    Scan,
    ScanAvailableProbe,
    ScanCategory,
    ScanProbe,
    CreditEstimate,
)
```

Methods:

- <code title="post /v2/scans">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">create</a>(\*\*<a href="src/giskard_hub/types/scan.py">params</a>) -> <a href="./src/giskard_hub/types/scan.py">Scan</a></code>
- <code title="get /v2/scans/{scan_id}">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">retrieve</a>(scan_id, \*\*<a href="src/giskard_hub/types/scan.py">params</a>) -> <a href="./src/giskard_hub/types/scan.py">Scan</a></code>
- <code title="get /v2/scans">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">list</a>(\*\*<a href="src/giskard_hub/types/scan.py">params</a>) -> List[<a href="./src/giskard_hub/types/scan.py">Scan</a>]</code>
- <code title="delete /v2/scans/{scan_id}">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">delete</a>(scan_id) -> None</code>
- <code title="delete /v2/scans">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/scan.py">params</a>) -> None</code>
- <code title="get /v2/scan-categories">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">list_categories</a>() -> List[<a href="./src/giskard_hub/types/scan.py">ScanCategory</a>]</code>
- <code title="get /v2/scans/{scan_id}/probes">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">list_probes</a>(scan_id) -> List[<a href="./src/giskard_hub/types/scan.py">ScanProbe</a>]</code>
- <code title="get /v2/scan-available-probes">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">list_available_probes</a>() -> List[<a href="./src/giskard_hub/types/scan.py">ScanAvailableProbe</a>]</code>
- <code title="post /v2/scans/estimate">client.scans.<a href="./src/giskard_hub/resources/scans/scans.py">estimate</a>(\*\*<a href="src/giskard_hub/types/scan.py">params</a>) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>

## Probes

Types:

```python
from giskard_hub.types.scan import (
    ScanProbe,
    ScanProbeAttempt,
    ScanProbeAttemptSummary,
)
```

Methods:

- <code title="get /v2/scan-probes/{probe_id}">client.scans.probes.<a href="./src/giskard_hub/resources/scans/probes.py">retrieve</a>(probe_id) -> <a href="./src/giskard_hub/types/scan.py">ScanProbe</a></code>
- <code title="get /v2/scan-probes/{probe_id}/attempts">client.scans.probes.<a href="./src/giskard_hub/resources/scans/probes.py">list_attempts</a>(probe_id) -> List[<a href="./src/giskard_hub/types/scan.py">ScanProbeAttemptSummary</a>]</code>

## Attempts

Types:

```python
from giskard_hub.types.scan import (
    ReviewStatus,
    ScanProbeAttempt,
    Severity,
)
```

Methods:

- <code title="get /v2/scan-attempts/{probe_attempt_id}">client.scans.attempts.<a href="./src/giskard_hub/resources/scans/attempts.py">retrieve</a>(probe_attempt_id) -> <a href="./src/giskard_hub/types/scan.py">ScanProbeAttempt</a></code>
- <code title="patch /v2/scan-attempts/{probe_attempt_id}">client.scans.attempts.<a href="./src/giskard_hub/resources/scans/attempts.py">update</a>(probe_attempt_id, \*\*<a href="src/giskard_hub/types/scan.py">params</a>) -> <a href="./src/giskard_hub/types/scan.py">ScanProbeAttempt</a></code>

# ScheduledEvaluations

Types:

```python
from giskard_hub.types import (
    Agent,
    Dataset,
    ScheduledEvaluation,
    Evaluation,
    ErrorExecutionStatus,
    FrequencyOption,
    SuccessExecutionStatus,
)
```

Methods:

- <code title="post /v2/scheduled-evaluations">client.scheduled_evaluations.<a href="./src/giskard_hub/resources/scheduled_evaluations.py">create</a>(\*\*<a href="src/giskard_hub/types/scheduled_evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/scheduled_evaluation.py">ScheduledEvaluation</a></code>
- <code title="get /v2/scheduled-evaluations/{scheduled_evaluation_id}">client.scheduled_evaluations.<a href="./src/giskard_hub/resources/scheduled_evaluations.py">retrieve</a>(scheduled_evaluation_id, \*\*<a href="src/giskard_hub/types/scheduled_evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/scheduled_evaluation.py">ScheduledEvaluation</a></code>
- <code title="patch /v2/scheduled-evaluations/{scheduled_evaluation_id}">client.scheduled_evaluations.<a href="./src/giskard_hub/resources/scheduled_evaluations.py">update</a>(scheduled_evaluation_id, \*\*<a href="src/giskard_hub/types/scheduled_evaluation.py">params</a>) -> <a href="./src/giskard_hub/types/scheduled_evaluation.py">ScheduledEvaluation</a></code>
- <code title="get /v2/scheduled-evaluations">client.scheduled_evaluations.<a href="./src/giskard_hub/resources/scheduled_evaluations.py">list</a>(\*\*<a href="src/giskard_hub/types/scheduled_evaluation.py">params</a>) -> List[<a href="./src/giskard_hub/types/scheduled_evaluation.py">ScheduledEvaluation</a>]</code>
- <code title="delete /v2/scheduled-evaluations/{scheduled_evaluation_id}">client.scheduled_evaluations.<a href="./src/giskard_hub/resources/scheduled_evaluations.py">delete</a>(scheduled_evaluation_id) -> None</code>
- <code title="delete /v2/scheduled-evaluations">client.scheduled_evaluations.<a href="./src/giskard_hub/resources/scheduled_evaluations.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/scheduled_evaluation.py">params</a>) -> None</code>
- <code title="get /v2/scheduled-evaluations/{scheduled_evaluation_id}/evaluations">client.scheduled_evaluations.<a href="./src/giskard_hub/resources/scheduled_evaluations.py">list_evaluations</a>(scheduled_evaluation_id, \*\*<a href="src/giskard_hub/types/scheduled_evaluation.py">params</a>) -> List[<a href="./src/giskard_hub/types/evaluation.py">Evaluation</a>]</code>

# Scenarios

Types:

```python
from giskard_hub.types import (
    Scenario,
    ScenarioComment,
    ScenarioCheckConfigParam,
    Ids,
)
```

Methods:

- <code title="post /v2/scenarios">client.scenarios.<a href="./src/giskard_hub/resources/scenarios/scenarios.py">create</a>(\*\*<a href="src/giskard_hub/types/scenario.py">params</a>) -> <a href="./src/giskard_hub/types/scenario.py">Scenario</a></code>
- <code title="get /v2/scenarios/{scenario_id}">client.scenarios.<a href="./src/giskard_hub/resources/scenarios/scenarios.py">retrieve</a>(scenario_id) -> <a href="./src/giskard_hub/types/scenario.py">Scenario</a></code>
- <code title="patch /v2/scenarios/{scenario_id}">client.scenarios.<a href="./src/giskard_hub/resources/scenarios/scenarios.py">update</a>(scenario_id, \*\*<a href="src/giskard_hub/types/scenario.py">params</a>) -> <a href="./src/giskard_hub/types/scenario.py">Scenario</a></code>
- <code title="delete /v2/scenarios/{scenario_id}">client.scenarios.<a href="./src/giskard_hub/resources/scenarios/scenarios.py">delete</a>(scenario_id) -> None</code>
- <code title="delete /v2/scenarios">client.scenarios.<a href="./src/giskard_hub/resources/scenarios/scenarios.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/scenario.py">params</a>) -> None</code>
- <code title="patch /v2/scenarios">client.scenarios.<a href="./src/giskard_hub/resources/scenarios/scenarios.py">bulk_update</a>(\*\*<a href="src/giskard_hub/types/scenario.py">params</a>) -> <a href="./src/giskard_hub/types/common/__init__.py">Ids</a></code>
- <code title="post /v2/scenarios/bulk-move">client.scenarios.<a href="./src/giskard_hub/resources/scenarios/scenarios.py">bulk_move</a>(\*\*<a href="src/giskard_hub/types/scenario.py">params</a>) -> None</code>
- <code title="delete /v2/scenarios/{scenario_id}/comments/{comment_id}">client.scenarios.comments.<a href="./src/giskard_hub/resources/scenarios/comments.py">delete</a>(comment_id, \*, scenario_id) -> None</code>
- <code title="post /v2/scenarios/{scenario_id}/comments">client.scenarios.comments.<a href="./src/giskard_hub/resources/scenarios/comments.py">add</a>(scenario_id, \*\*params) -> <a href="./src/giskard_hub/types/scenario.py">ScenarioComment</a></code>
- <code title="patch /v2/scenarios/{scenario_id}/comments/{comment_id}">client.scenarios.comments.<a href="./src/giskard_hub/resources/scenarios/comments.py">edit</a>(comment_id, \*, scenario_id, \*\*params) -> <a href="./src/giskard_hub/types/scenario.py">ScenarioComment</a></code>

# TestCases (deprecated)

`client.test_cases` is a deprecated alias of `client.scenarios`. It calls the `/v2/scenarios` endpoints (mapping `test_case_ids` to `scenario_ids`) and emits a `DeprecationWarning` on every method call. The `TestCase` types are aliases of the `Scenario` types.

Types:

```python
from giskard_hub.types import (
    TestCase,
    TestCaseComment,
    TestCaseCheckConfigParam,
    ChatMessageWithMetadata,
    Ids,
)
```

Methods:

- <code title="post /v2/scenarios">client.test_cases.<a href="./src/giskard_hub/resources/test_cases/test_cases.py">create</a>(\*\*<a href="src/giskard_hub/types/test_case.py">params</a>) -> <a href="./src/giskard_hub/types/test_case.py">TestCase</a></code>
- <code title="get /v2/scenarios/{test_case_id}">client.test_cases.<a href="./src/giskard_hub/resources/test_cases/test_cases.py">retrieve</a>(test_case_id) -> <a href="./src/giskard_hub/types/test_case.py">TestCase</a></code>
- <code title="patch /v2/scenarios/{test_case_id}">client.test_cases.<a href="./src/giskard_hub/resources/test_cases/test_cases.py">update</a>(test_case_id, \*\*<a href="src/giskard_hub/types/test_case.py">params</a>) -> <a href="./src/giskard_hub/types/test_case.py">TestCase</a></code>
- <code title="delete /v2/scenarios/{test_case_id}">client.test_cases.<a href="./src/giskard_hub/resources/test_cases/test_cases.py">delete</a>(test_case_id) -> None</code>
- <code title="delete /v2/scenarios">client.test_cases.<a href="./src/giskard_hub/resources/test_cases/test_cases.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/test_case.py">params</a>) -> None</code>
- <code title="patch /v2/scenarios">client.test_cases.<a href="./src/giskard_hub/resources/test_cases/test_cases.py">bulk_update</a>(\*\*<a href="src/giskard_hub/types/test_case.py">params</a>) -> <a href="./src/giskard_hub/types/common/__init__.py">Ids</a></code>
- <code title="post /v2/scenarios/bulk-move">client.test_cases.<a href="./src/giskard_hub/resources/test_cases/test_cases.py">bulk_move</a>(\*\*<a href="src/giskard_hub/types/test_case.py">params</a>) -> None</code>

## Comments

Types:

```python
from giskard_hub.types import (
    TestCaseComment,
)
```

Methods:

- <code title="delete /v2/scenarios/{test_case_id}/comments/{comment_id}">client.test_cases.comments.<a href="./src/giskard_hub/resources/test_cases/comments.py">delete</a>(comment_id, \*, test_case_id) -> None</code>
- <code title="post /v2/scenarios/{test_case_id}/comments">client.test_cases.comments.<a href="./src/giskard_hub/resources/test_cases/comments.py">add</a>(test_case_id, \*\*<a href="src/giskard_hub/types/test_case.py">params</a>) -> <a href="./src/giskard_hub/types/test_case.py">TestCaseComment</a></code>
- <code title="patch /v2/scenarios/{test_case_id}/comments/{comment_id}">client.test_cases.comments.<a href="./src/giskard_hub/resources/test_cases/comments.py">edit</a>(comment_id, \*, test_case_id, \*\*<a href="src/giskard_hub/types/test_case.py">params</a>) -> <a href="./src/giskard_hub/types/test_case.py">TestCaseComment</a></code>

# Tasks

Types:

```python
from giskard_hub.types import (
    Task,
    TaskStatus,
    TaskPriority,
)
```

Methods:

- <code title="post /v2/tasks">client.tasks.<a href="./src/giskard_hub/resources/tasks.py">create</a>(\*\*<a href="src/giskard_hub/types/task.py">params</a>) -> <a href="./src/giskard_hub/types/task.py">Task</a></code>
- <code title="get /v2/tasks/{task_id}">client.tasks.<a href="./src/giskard_hub/resources/tasks.py">retrieve</a>(task_id) -> <a href="./src/giskard_hub/types/task.py">Task</a></code>
- <code title="patch /v2/tasks/{task_id}">client.tasks.<a href="./src/giskard_hub/resources/tasks.py">update</a>(task_id, \*\*<a href="src/giskard_hub/types/task.py">params</a>) -> <a href="./src/giskard_hub/types/task.py">Task</a></code>
- <code title="get /v2/tasks">client.tasks.<a href="./src/giskard_hub/resources/tasks.py">list</a>(\*\*<a href="src/giskard_hub/types/task.py">params</a>) -> List[<a href="./src/giskard_hub/types/task.py">Task</a>]</code>
- <code title="delete /v2/tasks/{task_id}">client.tasks.<a href="./src/giskard_hub/resources/tasks.py">delete</a>(task_id) -> None</code>
- <code title="delete /v2/tasks">client.tasks.<a href="./src/giskard_hub/resources/tasks.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/task.py">params</a>) -> None</code>

# PlaygroundChats

Types:

```python
from giskard_hub.types import (
    Agent,
    PlaygroundChat,
    PlaygroundChatSummary,
)
```

Methods:

- <code title="get /v2/playground-chats">client.playground_chats.<a href="./src/giskard_hub/resources/playground_chats.py">list</a>(\*\*<a href="src/giskard_hub/types/playground_chat.py">params</a>) -> List[<a href="./src/giskard_hub/types/playground_chat.py">PlaygroundChatSummary</a>]</code>
- <code title="get /v2/playground-chats/{chat_id}">client.playground_chats.<a href="./src/giskard_hub/resources/playground_chats.py">retrieve</a>(chat_id, \*\*<a href="src/giskard_hub/types/playground_chat.py">params</a>) -> <a href="./src/giskard_hub/types/playground_chat.py">PlaygroundChat</a></code>
- <code title="delete /v2/playground-chats">client.playground_chats.<a href="./src/giskard_hub/resources/playground_chats.py">delete</a>(chat_id) -> None</code>
- <code title="delete /v2/playground-chats">client.playground_chats.<a href="./src/giskard_hub/resources/playground_chats.py">bulk_delete</a>(\*\*<a href="src/giskard_hub/types/playground_chat.py">params</a>) -> None</code>

# Red Team Audits

Types:

```python
from giskard_hub.types import (
    CreditEstimate,
    RedTeamAudit,
    RedTeamAuditContent,
    RedTeamAuditCoverageMode,
    RedTeamAuditLogs,
    RedTeamAuditProgress,
    RedTeamAuditScanType,
    RedTeamAuditStatus,
)
```

Methods:

- <code title="post /v2/red-team-audits">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">create</a>(\*\*<a href="src/giskard_hub/types/red_team_audit.py">params</a>) -> <a href="./src/giskard_hub/types/red_team_audit.py">RedTeamAudit</a></code>
- <code title="post /v2/red-team-audits/import">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">upload</a>(\*\*<a href="src/giskard_hub/types/red_team_audit.py">params</a>) -> <a href="./src/giskard_hub/types/red_team_audit.py">RedTeamAudit</a></code>
- <code title="get /v2/red-team-audits/{audit_id}">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">retrieve</a>(audit_id) -> <a href="./src/giskard_hub/types/red_team_audit.py">RedTeamAudit</a></code>
- <code title="get /v2/red-team-audits">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">list</a>(\*\*<a href="src/giskard_hub/types/red_team_audit.py">params</a>) -> List[<a href="./src/giskard_hub/types/red_team_audit.py">RedTeamAudit</a>]</code>
- <code title="delete /v2/red-team-audits/{audit_id}">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">delete</a>(audit_id) -> None</code>
- <code title="get /v2/red-team-audits/{audit_id}/content">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">retrieve_content</a>(audit_id) -> <a href="./src/giskard_hub/types/red_team_audit.py">RedTeamAuditContent</a></code>
- <code title="get /v2/red-team-audits/{audit_id}/logs">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">retrieve_logs</a>(audit_id, \*\*<a href="src/giskard_hub/types/red_team_audit.py">params</a>) -> <a href="./src/giskard_hub/types/red_team_audit.py">RedTeamAuditLogs</a></code>
- <code title="post /v2/red-team-audits/estimate">client.red_team_audits.<a href="./src/giskard_hub/resources/red_team_audits.py">estimate</a>(\*\*<a href="src/giskard_hub/types/red_team_audit.py">params</a>) -> <a href="./src/giskard_hub/types/credit.py">CreditEstimate</a></code>

# Usage

Types:

```python
from giskard_hub.types import (
    CreditUsageSummary,
    CreditRates,
    CreditLedgerEntry,
    APIPaginatedMetadata,
)
```

Methods:

- <code title="get /v2/usage/credits">client.usage.<a href="./src/giskard_hub/resources/usage.py">retrieve_credits</a>(\*\*<a href="src/giskard_hub/types/credit.py">params</a>) -> <a href="./src/giskard_hub/types/credit.py">CreditUsageSummary</a></code>
- <code title="get /v2/usage/credits/rates">client.usage.<a href="./src/giskard_hub/resources/usage.py">retrieve_rates</a>() -> <a href="./src/giskard_hub/types/credit.py">CreditRates</a></code>
- <code title="get /v2/usage/credits/ledger">client.usage.<a href="./src/giskard_hub/resources/usage.py">list_ledger</a>(\*\*<a href="src/giskard_hub/types/credit.py">params</a>, include_metadata: bool = False) -> List[<a href="./src/giskard_hub/types/credit.py">CreditLedgerEntry</a>] | Tuple[List[<a href="./src/giskard_hub/types/credit.py">CreditLedgerEntry</a>], <a href="./src/giskard_hub/types/common/__init__.py">APIPaginatedMetadata</a>]</code>

# Users

## API Keys

Types:

```python
from giskard_hub.types import (
    HubApiKeyMetadata,
    CreatedHubApiKey,
    RotatedHubApiKey,
)
```

Methods:

- <code title="get /v2/users/current/api-keys">client.users.api_keys.<a href="./src/giskard_hub/resources/users.py">list</a>() -> List[<a href="./src/giskard_hub/types/user.py">HubApiKeyMetadata</a>]</code>
- <code title="post /v2/users/current/api-keys">client.users.api_keys.<a href="./src/giskard_hub/resources/users.py">create</a>(\*\*<a href="src/giskard_hub/types/user.py">params</a>) -> <a href="./src/giskard_hub/types/user.py">CreatedHubApiKey</a></code>
- <code title="delete /v2/users/current/api-keys/{key_id}">client.users.api_keys.<a href="./src/giskard_hub/resources/users.py">delete</a>(key_id) -> None</code>
- <code title="post /v2/users/current/api-keys/{key_id}/rotate">client.users.api_keys.<a href="./src/giskard_hub/resources/users.py">rotate</a>(key_id) -> <a href="./src/giskard_hub/types/user.py">RotatedHubApiKey</a></code>
