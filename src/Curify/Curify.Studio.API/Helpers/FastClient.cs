using Azure.Storage.Queues; // Needed for QueueClient
using Curify.Studio.API.Entities; // Needed for entities used in messages (if any)
using Curify.Studio.API.Models.Videos; // Needed for VideoQueueMessage
using Newtonsoft.Json; // Needed for JsonConvert (for serialization)
using System.Collections.Generic; // Needed for Dictionary
using System.Threading.Tasks; // Needed for Task
using System; // Needed for Exception, InvalidOperationException
using Microsoft.Extensions.Logging; // Needed for ILogger
using System.Text; // Needed for Encoding (although not strictly needed for SendMessageAsync)

namespace Curify.Studio.API.Helpers
{
    /// <summary>
    /// Client for interacting with Azure services, specifically Queue Storage for video processing messages.
    /// </summary>
    public class FastClient // Renamed from Helpers to clarify its role
    {
        // Removed HttpClient dependency
        private readonly Dictionary<string, QueueClient> _queueClients;
        private readonly ILogger<FastClient> _logger; // Added readonly

        // Renamed constructor to accept QueueClient dictionary
        public FastClient(Dictionary<string, QueueClient> queueClients, ILogger<FastClient> logger)
        {
            _queueClients = queueClients ?? throw new ArgumentNullException(nameof(queueClients));
            _logger = logger ?? throw new ArgumentNullException(nameof(logger));

            // Basic check to ensure required queues are present
            if (!_queueClients.ContainsKey("TranslateQueue"))
            {
                throw new InvalidOperationException("TranslateQueue client is not configured.");
            }
            if (!_queueClients.ContainsKey("UpdateTranslateQueue"))
            {
                throw new InvalidOperationException("UpdateTranslateQueue client is not configured.");
            }

            // No HttpClient configuration needed here
        }

        /// <summary>
        /// Sends a message to the translation queue to initiate video translation.
        /// </summary>
        /// <param name="message">The video queue message payload.</param>
        /// <returns>A Task representing the asynchronous operation.</returns>
        public async Task PostTranslateAsync(VideoQueueMessage message)
        {
            try
            {
                if (!_queueClients.TryGetValue("TranslateQueue", out var translateQueueClient) || translateQueueClient == null)
                {
                    _logger.LogError("TranslateQueue client is not available.");
                    throw new InvalidOperationException("TranslateQueue client is not available.");
                }

                // Serialize the message payload to JSON
                string messageText = JsonConvert.SerializeObject(message);

                _logger.LogInformation($"Sending translate message to queue for VideoId: {message.SourceVideoId}");

                // Send the message to the queue
                await translateQueueClient.SendMessageAsync(messageText);

                _logger.LogInformation($"Translate message sent to queue successfully for VideoId: {message.SourceVideoId}");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, $"An error occurred while sending translate message to queue for VideoId: {message.SourceVideoId}");
                throw;
            }
        }

        /// <summary>
        /// Sends a message to the update/regeneration queue to initiate video regeneration.
        /// </summary>
        /// <param name="message">The video queue message payload.</param>
        /// <returns>A Task representing the asynchronous operation.</returns>
        public async Task PostRegenerationAsync(VideoQueueMessage message)
        {
            try
            {
                if (!_queueClients.TryGetValue("UpdateTranslateQueue", out var updateTranslateQueueClient) || updateTranslateQueueClient == null)
                {
                    _logger.LogError("UpdateTranslateQueue client is not available.");
                    throw new InvalidOperationException("UpdateTranslateQueue client is not available.");
                }

                // Serialize the message payload to JSON
                string messageText = JsonConvert.SerializeObject(message);

                _logger.LogInformation($"Sending regeneration message to queue for VideoId: {message.SourceVideoId}");

                // Send the message to the queue
                await updateTranslateQueueClient.SendMessageAsync(messageText);

                _logger.LogInformation($"Regeneration message sent to queue successfully for VideoId: {message.SourceVideoId}");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, $"An error occurred while sending regeneration message to queue for VideoId: {message.SourceVideoId}");
                throw;
            }
        }
    }
}