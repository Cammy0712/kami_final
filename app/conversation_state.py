
from time import monotonic
from threading import RLock
from copy import deepcopy


conversation_states = {}

STATE_TIMEOUT = 600

state_lock = RLock()


def cleanup_expired_states():
    now = monotonic()

    with state_lock:
        expired_users = [
            user_id
            for user_id, state in conversation_states.items()
            if now - state["updated_at"] >= STATE_TIMEOUT
        ]

        for user_id in expired_users:
            conversation_states.pop(user_id, None)


def set_state(
    user_id: str,
    task: str,
    step: str,
    data: dict = None
):
    with state_lock:
        cleanup_expired_states()

        conversation_states[user_id] = {
            "task": task,
            "step": step,
            "data": deepcopy(data or {}),
            "updated_at": monotonic()
        }


def get_state(user_id: str):
    with state_lock:
        cleanup_expired_states()

        state = conversation_states.get(user_id)

        return deepcopy(state) if state else None


def update_state(
    user_id: str,
    step: str = None,
    data: dict = None
):
    with state_lock:
        cleanup_expired_states()

        state = conversation_states.get(user_id)

        if state is None:
            return None

        if step is not None:
            state["step"] = step

        if data is not None:
            state["data"].update(deepcopy(data))

        state["updated_at"] = monotonic()

        return deepcopy(state)


def clear_state(user_id: str):
    with state_lock:
        conversation_states.pop(user_id, None)


def has_state(user_id: str) -> bool:
    return get_state(user_id) is not None
