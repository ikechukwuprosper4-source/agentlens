from agentlens import TraceRecorder

trace = TraceRecorder("demo_trace.jsonl", run_id="quickstart")
trace.start(agent="demo-agent", goal="answer a greeting")
with trace.step("plan"):
    trace.model_call("demo-model", prompt_tokens=12, completion_tokens=8)
with trace.step("respond"):
    trace.tool_call("greeting", arguments={"name": "AgentLens"}, result={"text": "hello from AgentLens"})
trace.emit("step_finished", name="respond", output="hello from AgentLens")
trace.finish(status="success")
print("Wrote demo_trace.jsonl")
