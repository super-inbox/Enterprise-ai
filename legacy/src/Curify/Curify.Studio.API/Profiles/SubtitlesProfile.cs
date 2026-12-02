using AutoMapper;
using Curify.Studio.API.Entities;
using Curify.Studio.API.Models.Subtitles;

namespace Curify.Studio.API.Profiles
{
    public class SubtitlesProfile : Profile
    {
        public SubtitlesProfile()
        {
            CreateMap<Subtitle, SubtitleDto>();
        }
    }
}
