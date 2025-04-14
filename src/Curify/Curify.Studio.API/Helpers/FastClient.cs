using Curify.Studio.API.Entities;
using Curify.Studio.API.Models.Videos;
using Newtonsoft.Json;
using System.Text;

namespace Curify.Studio.API.Helpers
{
    public class FastClient
    {
        private readonly HttpClient client;

        private ILogger<FastClient> logger;

        public FastClient(HttpClient client, ILogger<FastClient> logger)
        {
            this.client = client;
            this.client.BaseAddress = new Uri("https://studio-fast-api.azurewebsites.net");
            this.client.DefaultRequestHeaders.Add("Accept", "application/json");
            this.logger = logger;
        }

        public async Task PostTranslateAsync(VideoQueueMessage message)
        {
            try
            {
                var requestId = Guid.NewGuid().ToString();
                using var requestMessage = new HttpRequestMessage(HttpMethod.Post, "translate");
                requestMessage.Headers.Add("X-Request-ID", requestId);
                requestMessage.Content = new StringContent(JsonConvert.SerializeObject(message), Encoding.UTF8, "application/json");
                var response = await this.client.SendAsync(requestMessage);
                response.EnsureSuccessStatusCode();
            }
            catch (HttpRequestException ex)
            {
                this.logger.LogError(ex, "Error creating item via API");
                throw;
            }
        }

        public async Task PostUpdateTranslateAsync(List<Subtitle> message)
        {
            try
            {
                var requestId = Guid.NewGuid().ToString();
                using var requestMessage = new HttpRequestMessage(HttpMethod.Post, "update-translate");
                requestMessage.Headers.Add("X-Request-ID", requestId);
                requestMessage.Content = new StringContent(JsonConvert.SerializeObject(message), Encoding.UTF8, "application/json");
                var response = await this.client.SendAsync(requestMessage);
                response.EnsureSuccessStatusCode();
            }
            catch (HttpRequestException ex)
            {
                this.logger.LogError(ex, "Error creating item via API");
                throw;
            }
        }
    }
}
