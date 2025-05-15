using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using Curify.Studio.API.Entities.Enum;

namespace Curify.Studio.API.Entities
{
    public class Video
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int VideoId { get; set; }

        [Required]
        public int UserId { get; set; }

        [ForeignKey("UserId")]
        public User User { get; set; } = null!; // Navigation property

        [Required]
        [MaxLength(255)]
        public string OriginalFilename { get; set; } = string.Empty;

        [Required]
        [MaxLength(255)] // Or longer, depending on your storage path structure
        public string StoredFilename { get; set; } = string.Empty; // Internal name/path in blob storage

        public DateTime UploadTimestamp { get; set; }

        [Required]
        public VideoStatus Status { get; set; }

        [Required]
        [MaxLength(10)] // e.g., "en", "es"
        public string OriginalLanguage { get; set; } = string.Empty;

        [Required]
        [MaxLength(10)] // e.g., "fr", "de"
        public string TargetLanguage { get; set; } = string.Empty;

        [Required]
        public AudioOption AudioOption { get; set; }

        public int SpeakerCount { get; set; }

        [Required]
        public bool SubtitlesEnabled { get; set; }

        [Required]
        [Column(TypeName = "decimal(18, 2)")] // Duration in minutes
        public decimal DurationMinutes { get; set; }

        [Column(TypeName = "decimal(18, 2)")] // Credits deducted for this job
        public decimal CreditsCost { get; set; }

        public DateTime? CompletedAt { get; set; } // Nullable until processing is complete
        public bool IsDeleted { get; set; }
        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }

        public ICollection<VideoLine> VideoLines { get; set; } = new List<VideoLine>(); // Navigation property
        public ICollection<Transaction> Transactions { get; set; } = new List<Transaction>(); // Navigation property (for usage deductions)
    }
}