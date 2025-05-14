using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace Curify.Studio.API.Entities
{
    public class SubscriptionPlan
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int PlanId { get; set; }

        [Required]
        [MaxLength(100)]
        public string PlanName { get; set; } = string.Empty;

        [Required]
        [Column(TypeName = "decimal(18, 2)")]
        public decimal MonthlyFee { get; set; }

        [Required]
        [Column(TypeName = "decimal(18, 2)")]
        public decimal IncludedHours { get; set; }

        [Required]
        [Column(TypeName = "decimal(18, 2)")]
        public decimal ExtraHourPrice { get; set; }

        [Column(TypeName = "decimal(18, 2)")]
        public decimal FreeCredits { get; set; } // Can be defined per plan

        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }

        public ICollection<Subscription> Subscriptions { get; set; } = new List<Subscription>(); // Navigation property
    }
}