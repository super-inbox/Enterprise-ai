using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using Curify.Studio.API.Entities.Enum; // Assuming TransactionType enum is here

namespace Curify.Studio.API.Entities
{
    public class Transaction
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int TransactionId { get; set; }

        public int UserId { get; set; } // Foreign key to User
        public User User { get; set; } = null!; // Navigation property

        [Required]
        public TransactionType TransactionType { get; set; } // e.g., CreditPurchase, UsageDeduction

        [Column(TypeName = "decimal(18, 2)")]
        public decimal Amount { get; set; } // Positive for credits added, negative for credits deducted

        [Required]
        [StringLength(3)]
        public string Currency { get; set; } = string.Empty; // e.g., "USD" for payment, "POINTS" for credit

        [Required]
        public DateTime TransactionDate { get; set; }

        [StringLength(500)]
        public string Description { get; set; } = string.Empty;

        public int? VideoId { get; set; } // Optional: Link to a specific video if it's a usage deduction
        public Video? Video { get; set; } // Navigation property

        // --- NEW PROPERTIES ---
        [StringLength(50)] // Stripe Payment Intent IDs are typically 27 chars, 50 is safe
        public string? StripePaymentIntentId { get; set; } // Stores the Stripe Payment Intent ID

        [Required]
        [StringLength(20)] // e.g., "pending", "succeeded", "failed", "requires_confirmation"
        public string Status { get; set; } = "pending"; // Default status for new transactions

        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }
    }
}