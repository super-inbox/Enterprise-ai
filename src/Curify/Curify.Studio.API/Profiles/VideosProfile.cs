using AutoMapper;
using Curify.Studio.API.Entities;
using Curify.Studio.API.Models.Videos;

namespace Curify.Studio.API.Profiles
{
    public class VideosProfile : Profile
    {
        public VideosProfile()
        {
            CreateMap<Video, VideoUploadDto>();
            CreateMap<Video, VideoDto>()
                .ForMember(dest => dest.Versions, src => src.Ignore());
            CreateMap<VideoUpdateDto, Video>()
                .ForAllMembers(opts => opts.Condition((src, dest, srcMember, destMember, context) =>
                {
                    if (srcMember is string str) return !string.IsNullOrWhiteSpace(str);
                    return srcMember != null;
                }));
        }
    }
}
