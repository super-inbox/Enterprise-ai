using Curify.Studio.API.Entities;
using Curify.Studio.API.Helpers;
using Curify.Studio.API.Infrastructure.Repository;
using Curify.Studio.API.Models.DtoParameters;
using Curify.Studio.API.Models.Videos;

namespace Curify.Studio.API.Infrastructure.Services
{
    public interface IVideosRepository
        : IRepositoryBase<Video>, IRepositoryBaseById<Video, string>
    {
        Task<PagedList<VideoDto>> GetAllAsync(string userId, VideoResourceParameters parameters);

        Task<Video?> GetVideoAsync(string videoId);

        Task<List<Video>> GetVideosByFamilyIdAsync(string familyId);
    }
}
