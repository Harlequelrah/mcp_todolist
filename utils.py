from pydantic_ai.messages import (
    ModelRequest,
    ModelResponse,
    ToolCallPart,
    ToolReturnPart,
)


def print_tool_calls(result) -> None:
    calls: dict[str, tuple[ToolCallPart, object]] = {}
    returns: dict[str, tuple[ToolReturnPart, object]] = {}

    for message in result.all_messages():
        if isinstance(message, ModelResponse):
            for part in message.parts:
                if isinstance(part, ToolCallPart):
                    calls[part.tool_call_id] = (part, message.timestamp)
        elif isinstance(message, ModelRequest):
            for part in message.parts:
                if isinstance(part, ToolReturnPart):
                    returns[part.tool_call_id] = (part, message.timestamp)

    for call_id, (call, call_ts) in calls.items():
        ret_entry = returns.get(call_id)
        ret, ret_ts = ret_entry if ret_entry else (None, None)

        duration_str = "n/a"
        if ret and call_ts and ret_ts:
            elapsed_ms = (ret_ts - call_ts).total_seconds() * 1000
            duration_str = f"{elapsed_ms:.1f} ms"

        print(f"Tool    : {call.tool_name}")
        print(f"Args    : {call.args}")
        print(f"Durée   : {duration_str}")
        print(f"Retour  : {ret.content if ret else 'aucun retour'}")
        print("-" * 40)
