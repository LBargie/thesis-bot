import asyncio
import duckdb
from thesis_bot.agents import Deps
from thesis_bot.agents.thesis import agent as thesis_agent
from thesis_bot.agents.headers import agent as headers_agent


async def main():
    # user = "Summarise the findings of the thesis related to spacer groups and the stability of oligonucleotide-gold nanoparticle conjugates"
    # user = """
    # What experimental evidence is there in the thesis for the role of spacer groups in the stability of oligonucleotide-gold nanoparticle conjugates?
    # Return the results in a format suitable for a scientific presentation, e.g. powerpoint slides. Use tables to summaruse the results where appropriate. 
    # """
    # user = "What is the experimental procedure for preparing gold nanoparticles?"
    # user = "Summarise the key findings in the thesis related to the hybridisation of oligonucleotide-gold nanoparticle conjugates"
    user = "Can you suggest some potential future research directions based on the findings of the thesis related to the stability of oligonucleotide-gold nanoparticle conjugates and the role of the spacer groups?"
    
    deps = Deps(chunks_db=duckdb.connect("./chunks/chunks.db"), n_headers=5)

    headers_response = await headers_agent.run(user, deps=deps)
    print("Headers response:", headers_response.output)

    placeholders = ",".join(["?" for _ in headers_response.output.headings])
    deps.chunks_db.execute(
        f"CREATE OR REPLACE TABLE relevant_chunks AS SELECT * FROM chunks WHERE headings IN ({placeholders})",
        headers_response.output.headings
    )

    thesis_response = await thesis_agent.run(user, deps=deps)
    print("Thesis response:", thesis_response.output)

    deps.chunks_db.close()

if __name__ == "__main__":
    asyncio.run(main())
