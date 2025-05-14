using System.ComponentModel.DataAnnotations;

namespace Curify.Studio.API.Models.DtoParameters
{
    /// <summary>
    /// DTO for capturing resource parameters when querying a collection of videos,
    /// typically used for pagination, filtering, and sorting.
    /// </summary>
    public class VideoResourceParameters
    {
        private const int MaxPageSize = 50; // Define a maximum allowed page size
        private int _pageSize = 10; // Default page size

        /// <summary>
        /// The page number to retrieve (defaults to 1).
        /// </summary>
        [Range(1, int.MaxValue, ErrorMessage = "Page number must be 1 or greater.")]
        public int PageNumber { get; set; } = 1;

        /// <summary>
        /// The number of items per page (defaults to 10, max 50).
        /// </summary>
        [Range(1, MaxPageSize, ErrorMessage = "Page size must be between 1 and {MaxPageSize}.")]
        public int PageSize
        {
            get => _pageSize;
            set => _pageSize = (value > MaxPageSize) ? MaxPageSize : value;
        }

        // --- Add properties for filtering if needed ---

        // /// <summary>
        // /// Filter videos by their processing status.
        // /// </summary>
        // public string? Status { get; set; } // Example: "Completed", "Processing"

        // /// <summary>
        // /// Filter videos by their target language.
        // /// </summary>
        // public string? TargetLanguage { get; set; } // Example: "es", "fr"

        // /// <summary>
        // /// Search term for filtering videos by filename or description.
        // /// </summary>
        // public string? SearchQuery { get; set; }

        // --- Add properties for sorting if needed ---

        // /// <summary>
        // /// Field to sort the videos by (e.g., "uploadDate", "filename", "status").
        // /// Add "-desc" for descending order (e.g., "uploadDate-desc").
        // /// </summary>
        // public string? OrderBy { get; set; }
    }
}