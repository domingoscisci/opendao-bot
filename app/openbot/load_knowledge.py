from agent.contextor import knowledge as contextor
from agno.knowledge.reader.markdown_reader import MarkdownReader
from agent.extractor import knowledge as extractor
from agno.knowledge.reader.json_reader import JSONReader
from agno.knowledge.chunking.agentic import AgenticChunking


contextor.add_content(path="knowledge/md", reader=MarkdownReader(), upsert=True)
extractor.add_content(
    path="knowledge/json",
    reader=JSONReader(
        chunking_strategy=AgenticChunking(),
    ),
    upsert=True,
)
