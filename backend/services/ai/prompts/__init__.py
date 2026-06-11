from backend.services.ai.prompts.a1_prompt import get_a1_prompt
from backend.services.ai.prompts.a2_prompt import get_a2_prompt
from backend.services.ai.prompts.b1_prompt import get_b1_prompt
from backend.services.ai.prompts.b2_prompt import get_b2_prompt
from backend.services.ai.prompts.c1_prompt import get_c1_prompt

def get_prompt_for_level(level, day, task_count, topic=None):
    prompts = {
        'A1': get_a1_prompt,
        'A2': get_a2_prompt,
        'B1': get_b1_prompt,
        'B2': get_b2_prompt,
        'C1': get_c1_prompt
    }
    func = prompts.get(level, get_b1_prompt)
    return func(day, task_count, topic)