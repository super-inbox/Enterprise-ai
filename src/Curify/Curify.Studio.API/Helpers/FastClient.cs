using Curify.Studio.API.Entities; // Needed for VideoQueueMessage or other entities
using Curify.Studio.API.Models.Videos; // Needed for VideoQueueMessage
using Newtonsoft.Json; // Needed for JsonConvert
using System.Text; // Needed for Encoding.UTF8
using System.Net.Http; // Needed for HttpClient
using System.Threading.Tasks; // Needed for Task
using System; // Needed for Uri and Guid
using Microsoft.Extensions.Logging; // Needed for ILogger

namespace Curify.Studio.API.Helpers
{
    public class FastClient // Renamed from Helpers to clarify its role
    {
        private readonly HttpClient client;
        private readonly ILogger<FastClient> logger; // Added readonly

        public FastClient(HttpClient client, ILogger<FastClient> logger) // Added ILogger injection
        {
            this.client = client;
            // Set BaseAddress in Program.cs where the HttpClient is configured, not here
            // This allows configuration via appsettings.json
            // this.client.BaseAddress = new Uri("https://studio-fast-api.azurewebsites.net");

            this.client.DefaultRequestHeaders.Add("Accept", "application/json");
            this.logger = logger; // Assign injected logger
        }

        /// <summary>
        /// Sends a request to the Azure Function App to initiate video translation.
        /// </summary>
        /// <param name="message">The video queue message payload.</param>
        /// <returns>A Task representing the asynchronous operation.</returns>
        public async Task PostTranslateAsync(VideoQueueMessage message)
        {
            try
            {
                var requestId = Guid.NewGuid().ToString();
                // Use a specific endpoint for translation on your Azure Function App
                using var requestMessage = new HttpRequestMessage(HttpMethod.Post, "translate"); // Assuming "translate" is the route
                requestMessage.Headers.Add("X-Request-ID", requestId);
                requestMessage.Content = new StringContent(JsonConvert.SerializeObject(message), Encoding.UTF8, "application/json");

                this.logger.LogInformation($"Sending translate request to Function App for VideoId: {message.SourceVideoId}");

                var response = await this.client.SendAsync(requestMessage);
                response.EnsureSuccessStatusCode(); // Throw HttpRequestException for bad status codes

                this.logger.LogInformation($"Translate request successful for VideoId: {message.SourceVideoId}");
            }
            catch (HttpRequestException ex)
            {
                this.logger.LogError(ex, $"Error sending translate request to Function App for VideoId: {message.SourceVideoId}");
                // Depending on your error handling strategy, you might re-throw or handle differently
                throw;
            }
             catch (Exception ex) // Catch other potential exceptions during serialization/sending
            {
                this.logger.LogError(ex, $"An unexpected error occurred while sending translate request for VideoId: {message.SourceVideoId}");
                throw;
            }
        }

        /// <summary>
        /// Sends a request to the Azure Function App to initiate video regeneration.
        /// </summary>
        /// <param name="message">The video queue message payload.</param>
        /// <returns>A Task representing the asynchronous operation.</returns>
        public async Task PostRegenerationAsync(VideoQueueMessage message)
        {
            try
            {
                var requestId = Guid.NewGuid().ToString();
                // Use a specific endpoint for regeneration on your Azure Function App
                using var requestMessage = new HttpRequestMessage(HttpMethod.Post, "regenerate"); // Assuming "regenerate" is the route
                requestMessage.Headers.Add("X-Request-ID", requestId);
                requestMessage.Content = new StringContent(JsonConvert.SerializeObject(message), Encoding.UTF8, "application/json");

                 this.logger.LogInformation($"Sending regeneration request to Function App for VideoId: {message.SourceVideoId}");

                var response = await this.client.SendAsync(requestMessage);
                response.EnsureSuccessStatusCode(); // Throw HttpRequestException for bad status codes

                this.logger.LogInformation($"Regeneration request successful for VideoId: {message.SourceVideoId}");
            }
            catch (HttpRequestException ex)
            {
                this.logger.LogError(ex, $"Error sending regeneration request to Function App for VideoId: {message.SourceVideoId}");
                // Depending on your error handling strategy, you might re-throw or handle differently
                throw;
            }
             catch (Exception ex) // Catch other potential exceptions during serialization/sending
            {
                this.logger.LogError(ex, $"An unexpected error occurred while sending regeneration request for VideoId: {message.SourceVideoId}");
                throw;
            }
        }
    }
}