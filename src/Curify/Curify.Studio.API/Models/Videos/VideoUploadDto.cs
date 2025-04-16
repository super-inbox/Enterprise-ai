using Curify.Studio.API.Entities.Enum;

namespace Curify.Studio.API.Models.Videos
{
    public class VideoUploadDto
    {
        public string Id { get; set; }

        public string VideoName { get; set; }

        public string Description { get; set; }

        public VideoStatus Status { get; set; }

        public string Language { get; set; }
    }
}
