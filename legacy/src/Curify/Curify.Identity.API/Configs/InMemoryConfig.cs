using Duende.IdentityServer.Models;

namespace Curify.Identity.API.Configs
{
    public static class InMemoryConfig
    {
        public static IEnumerable<ApiResource> GetApiResources() =>
        [
            new ApiResource("core.api", "Core API")
        ];

        public static IEnumerable<Client> GetClients() =>
        [
            new Client
            {
                ClientId = "frontend",
                ClientSecrets = [new Secret("secret".Sha256())],
                AllowedGrantTypes = GrantTypes.ResourceOwnerPasswordAndClientCredentials,
                AllowedScopes = ["core.api"]
            }
        ];
    }
}
