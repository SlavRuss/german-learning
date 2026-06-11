import json
import random
import os
from datetime import datetime

TOPICS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "topics.json")

def load_topics():
    with open(TOPICS_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_random_topic(level):
    topics = load_topics()
    level_topics = topics.get(level, topics.get("A1", []))
    if not level_topics:
        return "общие"
    return random.choice(level_topics)

def get_topic_for_word(level):
    return get_random_topic(level)

def get_topic_for_lesson(level, day):
    random.seed(day)
    topic = get_random_topic(level)
    random.seed(None)
    return topic

def add_topic(level, topic):
    topics = load_topics()
    if level not in topics:
        topics[level] = []
    if topic not in topics[level]:
        topics[level].append(topic)
    with open(TOPICS_PATH, 'w', encoding='utf-8') as f:
        json.dump(topics, f, ensure_ascii=False, indent=2)

def remove_topic(level, topic):
    topics = load_topics()
    if level in topics and topic in topics[level]:
        topics[level].remove(topic)
    with open(TOPICS_PATH, 'w', encoding='utf-8') as f:
        json.dump(topics, f, ensure_ascii=False, indent=2)

def get_all_topics():
    return load_topics()