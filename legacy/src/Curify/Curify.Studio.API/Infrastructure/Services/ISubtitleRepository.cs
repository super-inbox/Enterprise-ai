using Curify.Studio.API.Entities;
using Curify.Studio.API.Infrastructure.Repository;

namespace Curify.Studio.API.Infrastructure.Services
{
    public interface ISubtitleRepository
        : IRepositoryBase<Subtitle>, IRepositoryBaseById<Subtitle, int>
    {
        Task<List<Subtitle>> GetSubtitlesByVideoIdAsync(string videoId);
    }
}
