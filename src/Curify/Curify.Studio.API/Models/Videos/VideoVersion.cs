using Curify.Studio.API.Entities.Enum;

namespace Curify.Studio.API.Models.Videos
{
    public class VideoVersion
    {
        public string Id { get; set; }

        public VideoStatus Status { get; set; }

        public string? Language { get; set; }
    }
}
