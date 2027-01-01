"""Question -> SQL: one prompt, one strict model call, then every check."""

from governed_data_agent.answer import RESPONSE_FORMAT, AnswerParser
from governed_data_agent.llm import ModelClient
from governed_data_agent.prompt import MessageBuilder
from governed_data_agent.records import GenerationResult
from governed_data_agent.validate import SqlValidator


class SqlGenerator:
    """Composes a prompt builder, a model client, the answer parser and a SQL validator."""

    def __init__(
        self,
        client: ModelClient,
        prompt: MessageBuilder,
        validator: SqlValidator,
        parser: AnswerParser | None = None,
    ) -> None:
        self.client = client
        self.prompt = prompt
        self.validator = validator
        self.parser = parser or AnswerParser()

    def run(self, question: str) -> GenerationResult:
        """Ask once and check the answer. The SQL checks run only when there is SQL."""
        reply = self.client.complete(self.prompt.build(question), RESPONSE_FORMAT)
        answer, checks = self.parser.parse(reply)
        if answer is not None and answer.sql is not None:
            checks += self.validator.validate(answer.sql)
        return GenerationResult(question=question, reply=reply, answer=answer, checks=checks)
