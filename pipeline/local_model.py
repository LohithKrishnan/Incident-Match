"""Adapt a local llama.cpp chat server to the batch extraction command."""

import argparse
import json
import sys
from urllib.request import ProxyHandler, Request, build_opener

from .extraction import FIELDS

FIELD = {
    "type": "object",
    "properties": {
        "value": {"type": ["string", "null"]},
        "evidence": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
    },
    "required": ["value", "evidence"],
    "additionalProperties": False,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8091)
    args = parser.parse_args()
    prompt = json.load(sys.stdin.buffer)
    body = {
        "model": "local",
        "messages": [
            {"role": "system", "content": prompt["prompt"]},
            {"role": "user", "content": prompt["text"]},
        ],
        "temperature": 0,
        "max_tokens": 400,
        "response_format": {
            "type": "json_object",
            "schema": {
                "type": "object", "properties": dict.fromkeys(FIELDS, FIELD),
                "required": list(FIELDS), "additionalProperties": False,
            },
        },
    }
    request = Request(
        f"http://127.0.0.1:{args.port}/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with build_opener(ProxyHandler({})).open(request, timeout=170) as response:
        result = json.load(response)
    usage = result.get("usage", {})
    message = result["choices"][0]["message"]["content"]
    try:
        extracted = json.loads(message)
    except (json.JSONDecodeError, TypeError):
        extracted = {}
    print(json.dumps({
        "response": extracted,
        "usage": {"input_tokens": usage.get("prompt_tokens"), "output_tokens": usage.get("completion_tokens")},
    }))


if __name__ == "__main__":
    main()
