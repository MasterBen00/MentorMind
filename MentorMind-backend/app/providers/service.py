from app.providers.schemas import ProviderResource, ProviderSearchResponse


class ProviderAdapter:
    provider: str
    resource_type: str
    base_url: str

    def search(self, query: str) -> list[ProviderResource]:
        encoded = query.replace(" ", "+")
        return [
            ProviderResource(
                title=f"{self.provider} resources for {query}",
                url=self.base_url.format(query=encoded),
                provider=self.provider,
                resource_type=self.resource_type,
                reason=f"Adapter-ready result for {self.provider}; replace with authenticated API calls when keys are configured.",
            )
        ]


class YouTubeAdapter(ProviderAdapter):
    provider = "YouTube"
    resource_type = "video"
    base_url = "https://www.youtube.com/results?search_query={query}"


class GitHubAdapter(ProviderAdapter):
    provider = "GitHub"
    resource_type = "repository"
    base_url = "https://github.com/search?q={query}&type=repositories"


class GoogleBooksAdapter(ProviderAdapter):
    provider = "Google Books"
    resource_type = "book"
    base_url = "https://www.google.com/search?tbm=bks&q={query}"


class MarketplaceAdapter(ProviderAdapter):
    def __init__(self, provider: str, base_url: str) -> None:
        self.provider = provider
        self.resource_type = "course"
        self.base_url = base_url


class ProviderService:
    def __init__(self) -> None:
        self.adapters: dict[str, ProviderAdapter] = {
            "youtube": YouTubeAdapter(),
            "github": GitHubAdapter(),
            "google-books": GoogleBooksAdapter(),
            "coursera": MarketplaceAdapter("Coursera", "https://www.coursera.org/search?query={query}"),
            "udemy": MarketplaceAdapter("Udemy", "https://www.udemy.com/courses/search/?q={query}"),
            "pluralsight": MarketplaceAdapter("Pluralsight", "https://www.pluralsight.com/search?q={query}"),
            "oreilly": MarketplaceAdapter("O'Reilly", "https://www.oreilly.com/search/?query={query}"),
        }

    def search(self, provider: str, query: str) -> ProviderSearchResponse:
        adapter = self.adapters[provider]
        return ProviderSearchResponse(provider=adapter.provider, query=query, resources=adapter.search(query))

    def search_all(self, query: str) -> list[ProviderSearchResponse]:
        return [self.search(provider, query) for provider in self.adapters]
