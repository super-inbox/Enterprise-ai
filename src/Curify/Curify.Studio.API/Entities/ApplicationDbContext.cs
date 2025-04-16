using Microsoft.EntityFrameworkCore;

namespace Curify.Studio.API.Entities
{
    public class ApplicationDbContext(
        DbContextOptions<ApplicationDbContext> options) : DbContext(options)
    {
        public DbSet<Video> Videos { get; set; }

        public DbSet<Subtitle> Subtitles { get; set; }

        protected override void OnModelCreating(ModelBuilder builder)
        {
            base.OnModelCreating(builder);
        }
    }
}
