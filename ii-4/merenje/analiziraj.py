"""Summarize a `claude -p --output-format stream-json --verbose` log.

Main-agent context = input + cache_read + cache_creation tokens of each main-thread
assistant message (parent_tool_use_id is null). Subagent messages carry a parent id.
"""
import json
import sys
from collections import defaultdict


def ctx(u):
    return (u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
            + u.get("cache_creation_input_tokens", 0))


def main(path):
    main_ctx, sub_ctx = [], defaultdict(list)
    tools_main, tools_sub = defaultdict(int), defaultdict(int)
    seen = set()
    result = None
    agent_calls = []
    for line in open(path, encoding="utf-8"):
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "result":
            result = ev
        if ev.get("type") != "assistant":
            continue
        msg = ev["message"]
        parent = ev.get("parent_tool_use_id")
        for block in msg.get("content", []):
            if block.get("type") == "tool_use":
                (tools_sub if parent else tools_main)[block["name"]] += 1
                if block["name"] in ("Agent", "Task") and not parent:
                    agent_calls.append(block["input"].get("subagent_type"))
        mid = msg.get("id")
        if mid in seen:  # one API message can be split over several events
            continue
        seen.add(mid)
        c = ctx(msg.get("usage", {}))
        (sub_ctx[parent] if parent else main_ctx).append(c)

    print(f"== {path}")
    print(f"main turns: {len(main_ctx)}  main context final: {main_ctx[-1] if main_ctx else 0}"
          f"  peak: {max(main_ctx) if main_ctx else 0}")
    print(f"main tools: {dict(tools_main)}")
    print(f"subagent calls: {agent_calls}")
    for pid, cs in sub_ctx.items():
        print(f"  subagent {pid[-8:]}: turns {len(cs)} peak context {max(cs)}")
    print(f"subagent tools: {dict(tools_sub)}")
    if result:
        print(f"result: turns={result.get('num_turns')} duration_s={result.get('duration_ms', 0)/1000:.0f}"
              f" cost_usd={result.get('total_cost_usd')} is_error={result.get('is_error')}")
        for m, mu in (result.get("modelUsage") or {}).items():
            print(f"  model {m}: in={mu.get('inputTokens')} out={mu.get('outputTokens')}"
                  f" cache_read={mu.get('cacheReadInputTokens')} cache_write={mu.get('cacheCreationInputTokens')}")
        print("--- final report ---")
        print(result.get("result", "")[:3000])


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
