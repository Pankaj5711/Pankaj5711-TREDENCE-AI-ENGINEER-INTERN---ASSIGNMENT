import asyncio
from typing import Dict, Any, Callable, Optional
from app.storage import get_graph, update_run, get_run_state
from app.workflows.code_review import node_registry, tool_registry, condition_registry

MAX_ITERATIONS = 10  # Prevent infinite loops

async def run_workflow(run_id: str, send_message: Optional[Callable[[str], None]] = None):
    run = get_run_state(run_id)
    if not run:
        return

    graph_id = run["graph_id"]
    graph = get_graph(graph_id)
    if not graph:
        update_run(run_id, run["state"], "Error: Graph not found", "failed")
        return

    state = run["state"]
    log = run["log"]
    current_node = graph["edges"].get("start", graph["nodes"][0])  # Assume "start" or first node
    iteration = 0

    while current_node != "end" and iteration < MAX_ITERATIONS:
        if current_node not in node_registry:
            log_entry = f"Error: Node {current_node} not found"
            update_run(run_id, state, log_entry)
            if send_message:
                await send_message(log_entry)
            break

        node_func = node_registry[current_node]
        try:
            state = node_func(state, tool_registry)  # Pass tools to nodes
            log_entry = f"Executed {current_node} successfully"
        except Exception as e:
            log_entry = f"Error in {current_node}: {str(e)}"
            update_run(run_id, state, log_entry, "failed")
            if send_message:
                await send_message(log_entry)
            return

        update_run(run_id, state, log_entry)
        if send_message:
            await send_message(log_entry)

        # Determine next node
        if current_node in graph.get("conditions", {}):
            conditions = graph["conditions"][current_node]
            next_node = None
            for cond in conditions:
                if cond["condition"] == "default":
                    next_node = cond["next"]
                    break
                cond_func = condition_registry.get(cond["condition"])
                if cond_func and cond_func(state):
                    next_node = cond["next"]
                    break
            current_node = next_node or "end"
        else:
            current_node = graph["edges"].get(current_node, "end")

        state["iteration"] = state.get("iteration", 0) + 1
        iteration += 1
        await asyncio.sleep(0.1)  # Simulate async delay for long steps

    status = "completed" if current_node == "end" else "failed (max iterations)"
    update_run(run_id, state, f"Workflow {status}", status)
    if send_message:
        await send_message(f"Workflow {status}")