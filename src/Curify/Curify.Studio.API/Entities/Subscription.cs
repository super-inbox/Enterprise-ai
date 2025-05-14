using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace Curify.Studio.API.Entities
{
    public class Subscription
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int SubscriptionId { get; set; }

        [Required]
        public int UserId { get; set; }

        [ForeignKey("UserId")]
        public User User { get; set; } = null!; // Navigation property

        [Required]
        public int PlanId { get; set; }

        [ForeignKey("PlanId")]
        public SubscriptionPlan Plan { get; set; } = null!; // Navigation property

        public DateTime StartDate { get; set; }
        public DateTime EndDate { get; set; }

        [Required]
        public bool IsActive { get; set; }

        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }
    }
}