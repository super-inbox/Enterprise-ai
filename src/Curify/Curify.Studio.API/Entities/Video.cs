using Curify.Studio.API.Entities.Enum;
using System.ComponentModel.DataAnnotations;

namespace Curify.Studio.API.Entities
{
    public class Video
    {
        [Key]
        public string Id { get; set; } = Guid.NewGuid().ToString();

        [Required]
        public string VideoName { get; set; }

        public string? Description { get; set; }

        public string FilePath { get; set; }

        [Required]
        public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

        public DateTime? UpdatedAt { get; set; }

        public bool IsDeleted { get; set; }

        public string FamilyId { get; set; } = Guid.NewGuid().ToString();

        [Required]
        public string UserId { get; set; }

        //public User User { get; set; }

        public VideoStatus Status { get; set; }

        public string? Language { get; set; }
    }
}
