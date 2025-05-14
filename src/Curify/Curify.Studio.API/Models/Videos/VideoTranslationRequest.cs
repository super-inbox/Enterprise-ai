using System.ComponentModel.DataAnnotations;
using Curify.Studio.API.Entities.Enum; // Assuming AudioOption is used

namespace Curify.Studio.API.Models.Videos
{
    /// <summary>
    /// DTO for the request body when initiating a video translation job.
    /// </summary>
    public class VideoTranslationRequest
    {
        /// <summary>
        /// The target language code for the translation (e.g., "es", "fr").
        /// </summary>
        [Required]
        [StringLength(10)]
        public string TargetLanguage { get; set; } = string.Empty;

        /// <summary>
        /// The preferred audio option for the translated video.
        /// </summary>
        [Required]
        public AudioOption AudioOption { get; set; }

        /// <summary>
        /// The number of speakers in the video.
        /// </summary>
        [Required]
        [Range(0, 10)] // Example range, adjust as needed
        public int SpeakerCount { get; set; }

        /// <summary>
        /// Indicates whether subtitles should be generated for the translated video.
        /// </summary>
        [Required]
        public bool SubtitlesEnabled { get; set; }

        // Add any other parameters needed to configure the translation job
        // e.g., Quality settings, specific voice preferences, etc.
    }
}