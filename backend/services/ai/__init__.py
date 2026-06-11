from backend.services.ai.unified_client import unified_client
from backend.services.ai.generator import generator
from backend.services.ai.word_generator import word_generator
from backend.services.ai.answer_shuffler import (
    shuffle_multiple_choice_task,
    shuffle_all_tasks_in_lesson,
    shuffle_lesson_after_generation
)
from backend.services.ai.image_database import (
    get_images_by_level,
    get_images_by_category,
    get_random_image,
    get_random_images
)
from backend.services.ai.image_tasks import (
    generate_image_choice_task,
    generate_image_matching_task,
    should_add_image_tasks,
    add_image_tasks_to_lesson
)