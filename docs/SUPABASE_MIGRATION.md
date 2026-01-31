# Supabase Migration Guide

This guide explains how to migrate the Django backend to use Supabase PostgreSQL database.

## Prerequisites

1. Supabase account and project created
2. Database connection string from Supabase
3. Django backend set up and working locally

## Migration Steps

### 1. Get Supabase Connection String

1. Go to your Supabase project dashboard
2. Navigate to **Settings** → **Database**
3. Find the **Connection string** section
4. Copy the **URI** connection string (it looks like):
   ```
   postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres
   ```

### 2. Update Environment Variables

Edit `backend/.env`:

```env
# Change from SQLite to PostgreSQL
DATABASE_URL=postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres

# Or use connection pooling (recommended for production)
# DATABASE_URL=postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres?pgbouncer=true

# Update CORS if deploying frontend
CORS_ORIGINS=https://your-frontend-domain.com,http://localhost:3000
```

### 3. Install PostgreSQL Driver (if not already installed)

The `requirements.txt` already includes `psycopg2-binary`, but if you need to install it:

```bash
pip install psycopg2-binary
```

### 4. Run Migrations

```bash
cd backend
python manage.py migrate
```

This will create all tables in your Supabase database.

### 5. Initialize Data

```bash
python manage.py init_data
```

This will create sample users, faculty, rooms, batches, and subjects.

### 6. Verify Connection

Test the connection:

```bash
python manage.py dbshell
```

You should see a PostgreSQL prompt if connected successfully.

## Supabase-Specific Features

### Connection Pooling

Supabase provides connection pooling. Use the pooler URL:

```env
DATABASE_URL=postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres?pgbouncer=true
```

### Row Level Security (RLS)

If you want to use Supabase's Row Level Security:

1. Enable RLS in Supabase dashboard
2. Create policies in Supabase SQL editor
3. Or use Django's permission system (current setup)

### Supabase Auth Integration (Future)

For future integration with Supabase Auth:

1. Install Supabase Python client:
   ```bash
   pip install supabase
   ```

2. Update settings.py:
   ```python
   from supabase import create_client
   
   SUPABASE_URL = os.getenv('SUPABASE_URL')
   SUPABASE_KEY = os.getenv('SUPABASE_KEY')
   supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
   ```

3. Use Supabase Auth instead of Django's JWT (optional)

## Environment Variables for Supabase

Add to `backend/.env`:

```env
# Supabase Configuration
SUPABASE_URL=https://[YOUR-PROJECT-REF].supabase.co
SUPABASE_KEY=[YOUR-ANON-KEY]
SUPABASE_SERVICE_KEY=[YOUR-SERVICE-ROLE-KEY]  # Keep secret!
```

## Troubleshooting

### Connection Timeout

- Check if your IP is allowed in Supabase dashboard
- Verify connection string is correct
- Try using connection pooling URL

### SSL Required

If Supabase requires SSL:

```env
DATABASE_URL=postgresql://...?sslmode=require
```

### Migration Errors

If migrations fail:

1. Check database permissions
2. Verify connection string
3. Try running migrations one app at a time:
   ```bash
   python manage.py migrate accounts
   python manage.py migrate faculty
   # etc.
   ```

## Production Checklist

- [ ] Update `SECRET_KEY` in production
- [ ] Set `DEBUG=False`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use Supabase connection pooling
- [ ] Set up environment variables securely
- [ ] Enable SSL for database connection
- [ ] Configure CORS for production frontend
- [ ] Set up database backups in Supabase
- [ ] Review and enable RLS policies if needed

## Rollback to SQLite

If you need to rollback:

```env
DATABASE_URL=sqlite:///./edugrid.db
```

Then run migrations again.

## Additional Resources

- [Supabase Database Docs](https://supabase.com/docs/guides/database)
- [Supabase Connection Pooling](https://supabase.com/docs/guides/database/connecting-to-postgres)
- [Django Database Configuration](https://docs.djangoproject.com/en/stable/ref/settings/#databases)

