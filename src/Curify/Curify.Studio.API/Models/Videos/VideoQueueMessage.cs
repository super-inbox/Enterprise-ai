using Curify.Studio.API.Entities.Enum; // Assuming AudioOption is used

namespace Curify.Studio.API.Models.Videos
{
    /// <summary>
    /// DTO representing the message payload sent to the Azure Function App
    /// to trigger video processing jobs (initial translation or regeneration).
    /// </summary>
    public class VideoQueueMessage
    {
        /// <summary>
        /// The ID of the source video entity in the database.
        /// </summary>
        public int SourceVideoId { get; set; }

        /// <summary>
        /// The ID of the target video entity in the database (nullable if the Function App creates it).
        /// </summary>
        public int? TargetVideoId { get; set; }

        /// <summary>
        /// The path or name of the source video file in blob storage.
        /// </summary>
        public string SourceFilePath { get; set; } = string.Empty;

        /// <summary>
        /// The language code of the source video.
        /// </summary>
        public string SourceLanguage { get; set; } = string.Empty;

        /// <summary>
        /// The target language code for translation/dubbing.
        /// </summary>
        public string TargetLanguage { get; set; } = string.Empty;

        /// <summary>
        /// The selected audio option for the output video.
        /// </summary>
        public AudioOption AudioOption { get; set; }

        /// <summary>
        /// The number of speakers detected or specified.
        /// </summary>
        public int SpeakerCount { get; set; }

        /// <summary>
        /// Indicates whether subtitles should be included in the output.
        /// </summary>
        public bool SubtitlesEnabled { get; set; }

        /// <summary>
        /// The type of job to be performed by the Function App (e.g., "InitialTranslation", "Regeneration").
        /// </summary>
        public string JobType { get; set; } = string.Empty;

        // Add any other data the Function App needs to process the video
        // e.g., Callback URL for status updates, User ID, etc.
        // public int UserId { get; set; }
        // public string CallbackUrl { get; set; } = string.Empty;
    }
}