using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using Curify.Studio.API.Entities.Enum;

namespace Curify.Studio.API.Entities
{
    public class Transaction
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int TransactionId { get; set; }

        [Required]
        public int UserId { get; set; }

        [ForeignKey("UserId")]
        public User User { get; set; } = null!; // Navigation property

        [Required]
        public TransactionType TransactionType { get; set; }

        [Required]
        [Column(TypeName = "decimal(18, 2)")]
        public decimal Amount { get; set; } // Positive for income, negative for deductions

        [Required]
        [MaxLength(3)] // e.g., "USD"
        public string Currency { get; set; } = string.Empty;

        public DateTime TransactionDate { get; set; }

        [MaxLength(500)] // Adjust length as needed
        public string? Description { get; set; }

        public int? VideoId { get; set; } // Nullable, for usage deductions related to a video

        [ForeignKey("VideoId")]
        public Video? Video { get; set; } // Navigation property

        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }
    }
}