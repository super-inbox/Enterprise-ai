using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using Curify.Studio.API.Entities.Enum;

namespace Curify.Studio.API.Entities
{
    public class User
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int UserId { get; set; }

        [Required]
        [MaxLength(255)]
        public string Email { get; set; } = string.Empty;

        [MaxLength(255)] // Hashed password length can vary
        public string? PasswordHash { get; set; } // Nullable for Google login

        [MaxLength(255)]
        public string? GoogleId { get; set; } // Nullable if not using Google login

        [Required]
        [MaxLength(50)]
        public string Username { get; set; } = string.Empty;

        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }

        [Required]
        public AccountType AccountType { get; set; }

        [Column(TypeName = "decimal(18, 2)")] // Adjust precision and scale as needed
        public decimal CurrentCredits { get; set; } // For pay-as-you-go

        public int? SubscriptionId { get; set; } // Nullable if not subscribed

        [ForeignKey("SubscriptionId")]
        public Subscription? Subscription { get; set; } // Navigation property

        public ICollection<Video> Videos { get; set; } = new List<Video>(); // Navigation property
        public ICollection<Transaction> Transactions { get; set; } = new List<Transaction>(); // Navigation property
    }
}