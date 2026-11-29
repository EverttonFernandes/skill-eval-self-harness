"""Read declarative policy YAML with bounded, non-executable input."""

import json
from typing import Any

import yaml
from yaml.tokens import AliasToken, AnchorToken, TagToken

from sesh.evaluation.contracts import EvaluationInputError, parse_json, validate


class PolicyLoader(yaml.SafeLoader):
    """Reject duplicate keys instead of silently overwriting policy fields."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict:
        keys = [self.construct_object(key, deep=deep) for key, _ in node.value]
        if any(not isinstance(key, str) for key in keys) or len(set(keys)) != len(keys):
            raise EvaluationInputError("Promotion policy keys must be unique strings.")
        return super().construct_mapping(node, deep=deep)


def load_policy(raw: bytes, schema: Any) -> dict:
    try:
        if any(isinstance(token, (AliasToken, AnchorToken, TagToken)) for token in yaml.scan(raw)):
            raise EvaluationInputError("Policy aliases, anchors, and explicit tags are unsupported.")
        loader = PolicyLoader(raw)
        try:
            document = loader.get_single_data()
        finally:
            loader.dispose()
        document = parse_json(json.dumps(document, allow_nan=False).encode())
    except (yaml.YAMLError, TypeError, RecursionError, ValueError) as error:
        if isinstance(error, EvaluationInputError):
            raise
        raise EvaluationInputError("Promotion policy must contain finite JSON-compatible YAML.") from error
    validate(schema, document)
    return document
