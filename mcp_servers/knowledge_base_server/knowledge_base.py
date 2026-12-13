from datetime import datetime 
from fastmcp import FastMCP
from rag import search
import logging

logger=logging.getLogger(__name__)

mcp= FastMCP("Knowledge base Server")


@mcp.tool()
def search_chunks(query, top_match=2):

    """This tool searches the knowledge base of the conmapty internal data such as :leave policies,rca, hr, medical policies, hiring process, use it only when the question is abou company policies or document ,return the most relevant result for the question"""

    logger.info(f"searching for {query}")

    r=search(query,top_match)

    if not r:
        logger.info("No matching chunks found")
        return ""

    
    blocks=[]

    for i in r:
        chunk_source=i["source"]
        chunk_id=i["chunk_id"]
        text=i["content"]
        score=i["score"]

        logger.info(f"score={score}, chunk id={chunk_id}, source={chunk_source}")

        header=f"[{chunk_source} #{chunk_id}]"
        block=f"{header}\n{text}"

        blocks.append(block)

    return "\n\n".join(blocks)        

 


mcp.run(show_banner=False)