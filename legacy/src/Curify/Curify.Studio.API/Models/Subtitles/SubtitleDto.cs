namespace Curify.Studio.API.Models.Subtitles
{
    public class SubtitleDto
    {
        public int SegmentIndex { get; set; }

        public float StartTime { get; set; }

        public float EndTime { get; set; }

        public string Text { get; set; }
    }
}
