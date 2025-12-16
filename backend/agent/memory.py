# Simple in-memory conversation memory

conversation_history = []

def add_message(role, content):
    conversation_history.append({"role": role, "content": content})

def get_context():
    return "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history])

def clear_memory():
    conversation_history.clear()
