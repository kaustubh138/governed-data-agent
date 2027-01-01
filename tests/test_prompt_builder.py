"""PromptBuilder.build: one system message with the blocks in tags, then the question alone."""

import re

from governed_data_agent.prompt import SCHEMA_SLICE, PromptBuilder
from governed_data_agent.records import Message

QUESTION = "Which projects have more than 5 overdue tasks?"


def build() -> list[Message]:
    return PromptBuilder().build(QUESTION)


def test_one_system_message_then_one_user_message() -> None:
    messages = build()
    assert [m["role"] for m in messages] == ["system", "user"]


def test_user_message_is_only_the_question() -> None:
    messages = build()
    assert messages[-1]["content"] == QUESTION


def test_question_is_not_repeated_in_the_system_message() -> None:
    messages = build()
    assert QUESTION not in messages[0]["content"]


def test_schema_slice_is_inside_a_schema_tag() -> None:
    messages = build()
    system = messages[0]["content"]
    block = re.search(r"<schema>(.*?)</schema>", system, re.S)
    assert block and SCHEMA_SLICE in block.group(1)


def test_three_tagged_examples() -> None:
    messages = build()
    system = messages[0]["content"]
    assert len(re.findall(r"<example>.*?</example>", system, re.S)) == 3


def test_schema_comes_before_the_examples() -> None:
    messages = build()
    system = messages[0]["content"]
    assert system.index("<schema>") < system.index("<example>")


def test_a_different_schema_slice_is_used() -> None:
    other = PromptBuilder(schema_slice="sale_order(id integer)").build(QUESTION)
    assert "sale_order(id integer)" in other[0]["content"]
