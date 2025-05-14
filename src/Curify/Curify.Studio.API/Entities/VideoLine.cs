using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace Curify.Studio.API.Entities
{
    public class VideoLine
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int LineId { get; set; }

        [Required]
        public int VideoId { get; set; }

        [ForeignKey("VideoId")]
        public Video Video { get; set; } = null!; // Navigation property

        [Required]
        public int LineNumber { get; set; }

        [Required]
        [Column(TypeName = "decimal(18, 3)")] // Start time in seconds (allowing milliseconds)
        public decimal StartTime { get; set; }

        [Required]
        [Column(TypeName = "decimal(18, 3)")] // End time in seconds (allowing milliseconds)
        public decimal EndTime { get; set; }

        [Required]
        public string OriginalText { get; set; } = string.Empty; // Initial transcription

        public string? UserEditedOriginalText { get; set; } // User's edited version of the original text

        public string? InitialTranslatedText { get; set; } // Result of the initial automatic translation

        public string? UserEditedTranslatedText { get; set; } // User's edited version of the translated text

        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }
    }
}