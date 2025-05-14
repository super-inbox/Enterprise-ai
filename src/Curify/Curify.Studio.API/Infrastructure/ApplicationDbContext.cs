using Microsoft.EntityFrameworkCore;
using Curify.Studio.API.Entities; // Assuming your entity classes are directly under the Entities folder
using Curify.Studio.API.Entities.Enum; // Include if you need to reference enums directly in DbContext config

namespace Curify.Studio.API.Entities // The namespace for your DbContext
{
    public class ApplicationDbContext : DbContext
    {
        public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
            : base(options)
        {
        }

        // Define DbSet properties for each of your entities
        public DbSet<User> Users { get; set; }
        public DbSet<SubscriptionPlan> SubscriptionPlans { get; set; }
        public DbSet<Subscription> Subscriptions { get; set; }
        public DbSet<Transaction> Transactions { get; set; }
        public DbSet<Video> Videos { get; set; }
        public DbSet<VideoLine> VideoLines { get; set; }

        // Optional: Configure model mapping, relationships, and constraints
        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {
            base.OnModelCreating(modelBuilder);

            // Example of configuring Decimal precision if needed (adjust as per your DB requirements)
            // modelBuilder.Entity<Transaction>()
            //     .Property(t => t.Amount)
            //     .HasColumnType("decimal(18, 2)");

            // Example of configuring Enum to string conversion (optional, EF Core can handle int by default)
            // modelBuilder.Entity<User>()
            //     .Property(u => u.AccountType)
            //     .HasConversion<string>();

            // Configure relationships based on your foreign keys
            // EF Core often infers these if navigation properties and foreign keys are set up correctly in entity classes,
            // but you can explicitly configure them here if needed.

            // modelBuilder.Entity<Video>()
            //    .HasOne(v => v.User)
            //    .WithMany(u => u.Videos)
            //    .HasForeignKey(v => v.UserId);

            // Add any other model configurations here
        }
    }
}