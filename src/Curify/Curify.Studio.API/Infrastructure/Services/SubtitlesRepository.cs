using Curify.Studio.API.Entities;
using Curify.Studio.API.Infrastructure.Repository;
using Microsoft.EntityFrameworkCore;

namespace Curify.Studio.API.Infrastructure.Services
{
    public class SubtitlesRepository(DbContext dbContext)
        : RepositoryBase<Subtitle, int>(dbContext), ISubtitleRepository
    {
        public async Task<List<Subtitle>> GetSubtitlesByVideoIdAsync(string videoId)
        {
            return await DbContext.Set<Subtitle>()
                .Where(s => s.VideoId == videoId)
                .OrderBy(s => s.SegmentIndex)
                .ToListAsync();
        }
    }
}
