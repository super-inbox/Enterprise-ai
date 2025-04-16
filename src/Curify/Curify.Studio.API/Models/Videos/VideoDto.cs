namespace Curify.Studio.API.Models.Videos
{
    public class VideoDto
    {
        public string Id { get; set; }

        public string VideoName { get; set; }

        public string Description { get; set; }

        public string FamilyId { get; set; }

        public DateTime CreatedAt { get; set; }

        public List<VideoVersion> Versions { get; set; } = [];
    }
}
