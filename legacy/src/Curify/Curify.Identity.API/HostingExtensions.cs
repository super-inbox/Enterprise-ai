using Curify.Identity.API.Migrations;
using Curify.Identity.API.Models;
using Curify.Identity.API.Pages.Admin.ApiScopes;
using Curify.Identity.API.Pages.Admin.Clients;
using Curify.Identity.API.Pages.Admin.IdentityScopes;
using Duende.IdentityServer;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc.RazorPages;
using Microsoft.EntityFrameworkCore;

namespace Curify.Identity.API;

internal static class HostingExtensions
{
    public static WebApplication ConfigureServices(this WebApplicationBuilder builder)
    {
        builder.AddServiceDefaults();
        builder.Services.AddRazorPages();
        bool isDevelopment = builder.Environment.IsDevelopment();
        string dbType = isDevelopment  ? "Sqlite" : "Postgres";
        var connectionString = builder.Configuration.GetConnectionString($"{dbType}Connection");
        if (isDevelopment)
        {
            builder.Services.AddDbContext<ApplicationDbContext>(options =>
            {
                options.UseSqlite(connectionString);
            });
        }
        else
        {
            builder.AddNpgsqlDbContext<ApplicationDbContext>("identitydb");
        }

        builder.Services.AddIdentity<ApplicationUser, ApplicationRole>(options =>
        {
            options.User = new UserOptions
            {
                RequireUniqueEmail = true
            };

            options.Password = new PasswordOptions
            {
                RequiredLength = 8,
                RequireDigit = true,
                RequiredUniqueChars = 3,
                RequireLowercase = true,
                RequireNonAlphanumeric = false,
                RequireUppercase = false
            };

            //options.Lockout = new LockoutOptions
            //{
            //    AllowedForNewUsers = true,
            //    DefaultLockoutTimeSpan = TimeSpan.FromHours(1),
            //    MaxFailedAccessAttempts = 3
            //};
            //options.SignIn = new SignInOptions
            //{
            //    RequireConfirmedEmail = true,
            //    RequireConfirmedPhoneNumber = true
            //};
            //options.ClaimsIdentity = new ClaimsIdentityOptions
            //{
            //    RoleClaimType = "IdentityRole",
            //    UserIdClaimType = "IdentityId",
            //    SecurityStampClaimType = "SecurityStamp",
            //    UserNameClaimType = "IdentityName"
            //};
        })
            .AddEntityFrameworkStores<ApplicationDbContext>()
            .AddDefaultTokenProviders();

        Action<DbContextOptionsBuilder> storeOptions = options =>
        {
            if (isDevelopment)
            {
                options.UseSqlite(connectionString, dbOpts => dbOpts.MigrationsAssembly(typeof(Program).Assembly.FullName));
            }
            else
            {
                options.UseNpgsql(connectionString, dbOpts => dbOpts.MigrationsAssembly(typeof(Program).Assembly.FullName));
            }
        };

        var isBuilder = builder.Services.AddIdentityServer(options =>
        {
            options.Events.RaiseErrorEvents = true;
            options.Events.RaiseInformationEvents = true;
            options.Events.RaiseFailureEvents = true;
            options.Events.RaiseSuccessEvents = true;

            // see https://docs.duendesoftware.com/identityserver/v5/fundamentals/resources/
            options.EmitStaticAudienceClaim = true;
        })
            // Remove following 3 line in production
            //.AddInMemoryApiResources(Configs.InMemoryConfig.GetApiResources())
            //.AddInMemoryClients(Configs.InMemoryConfig.GetClients())
            .AddTestUsers(TestUsers.Users)

            .AddAspNetIdentity<ApplicationUser>()
            // this adds the config data from DB (clients, resources, CORS)
            .AddConfigurationStore(options =>
            {
                options.ConfigureDbContext = storeOptions;
            })
            // this is something you will want in production to reduce load on and requests to the DB
            //.AddConfigurationStoreCache()
            //
            // this adds the operational data from DB (codes, tokens, consents)
            .AddOperationalStore(options =>
            {
                options.ConfigureDbContext = storeOptions;
            });

        if (builder.Environment.IsDevelopment())
        {
            isBuilder.AddDeveloperSigningCredential();
        }

        builder.Services.AddAuthentication()
            .AddGoogle(options =>
            {
                options.SignInScheme = IdentityServerConstants.ExternalCookieAuthenticationScheme;

                // register your IdentityServer with Google at https://console.developers.google.com
                // enable the Google+ API
                // set the redirect URI to https://localhost:5001/signin-google
                options.ClientId = "your-app-id";
                options.ClientSecret = "your-app-secret";
            })
            .AddFacebook(options =>
            {
                options.SignInScheme = IdentityServerConstants.ExternalCookieAuthenticationScheme;
                options.AppId = "your-app-id";
                options.AppSecret = "your-app-secret";
            })
            .AddTwitter(options =>
            {
                options.SignInScheme = IdentityServerConstants.ExternalCookieAuthenticationScheme;
                options.ConsumerKey = "your-consumer-key";
                options.ConsumerSecret = "your-consumer-secret";
            })
            .AddMicrosoftAccount(options =>
            {
                options.SignInScheme = IdentityServerConstants.ExternalCookieAuthenticationScheme;
                options.ClientId = "your-client-id";
                options.ClientSecret = "your-client-secret";
            });

        // this adds the necessary config for the simple admin/config pages
        {
            builder.Services.AddAuthorization(options =>
                options.AddPolicy("admin",
                    policy => policy.RequireClaim("sub", "1"))
            );

            builder.Services.Configure<RazorPagesOptions>(options =>
                options.Conventions.AuthorizeFolder("/Admin", "admin"));

            builder.Services.AddTransient<Pages.Portal.ClientRepository>();
            builder.Services.AddTransient<ClientRepository>();
            builder.Services.AddTransient<IdentityScopeRepository>();
            builder.Services.AddTransient<ApiScopeRepository>();
        }

        // if you want to use server-side sessions: https://blog.duendesoftware.com/posts/20220406_session_management/
        // then enable it
        //isBuilder.AddServerSideSessions();
        //
        // and put some authorization on the admin/management pages using the same policy created above
        //builder.Services.Configure<RazorPagesOptions>(options =>
        //    options.Conventions.AuthorizeFolder("/ServerSideSessions", "admin"));

        return builder.Build();
    }

    public static WebApplication ConfigurePipeline(this WebApplication app)
    {
        if (app.Environment.IsDevelopment())
        {
            app.UseDeveloperExceptionPage();
        }

        app.UseStaticFiles();
        app.UseRouting();
        app.UseIdentityServer();
        app.UseAuthorization();

        app.MapRazorPages()
            .RequireAuthorization();

        return app;
    }
}