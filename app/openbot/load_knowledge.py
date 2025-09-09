from agent.contextor import knowledge as contextor
from agent.extractor import knowledge as extractor


contextor.load(recreate=True, upsert=True)
extractor.load(recreate=True, upsert=True)
