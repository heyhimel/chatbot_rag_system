from django.contrib.postgres.search import SearchVector, SearchRank, SearchQuery
from .models import KnowledgeDocument

def retrieve_relevant_docs(query, top_k=2):
    search_query = SearchQuery(query)
    results = (
        KnowledgeDocument.objects
        .annotate(rank=SearchRank(SearchVector("title", "content"), search_query))
        .filter(rank__gte=0.1)
        .order_by("-rank")[:top_k]
    )
    return results
