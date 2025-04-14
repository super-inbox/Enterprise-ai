namespace Curify.Studio.API.Models.Videos
{
    public class VideoQueueMessage
    {
        public string SourceId { get; set; }

        public string FamilyId { get; set; }

        public string TargetId { get; set; }

        public string FileName { get; set; }

        public string SourceFilePath { get; set; }

        public string SourceLanguage { get; set; }

        public bool IsVoiceConvert { get; set; }

        public string TargetLanguage { get; set; }
    }
}
