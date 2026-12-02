namespace Curify.Studio.API.Entities
{
    public class Subtitle
    {
        public int Id { get; set; }

        public string VideoId { get; set; }

        public int SegmentIndex { get; set; }

        public float StartTime { get; set; }

        public float EndTime { get; set; }

        public string Text { get; set; }
    }
}
