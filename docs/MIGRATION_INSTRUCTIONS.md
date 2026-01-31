# Database Migration Instructions

## Option 1: Fresh Start (Recommended for Development)

Since we're restructuring the database with ForeignKey relationships, the easiest approach is to delete the old database and start fresh:

```bash
# Delete the old database
cd backend
rm edugrid.db  # or delete edugrid.db file manually

# Run migrations from scratch
python manage.py migrate

# Create superuser (if needed)
python manage.py createsuperuser

# Initialize sample data (if you have a management command)
python manage.py init_data
```

## Option 2: Manual Migration (If you have important data)

If you have important data you want to preserve, you'll need to:

1. **Backup your data**:
   ```bash
   python manage.py dumpdata > backup.json
   ```

2. **Delete the database**:
   ```bash
   rm edugrid.db
   ```

3. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Load data back** (you may need to modify the JSON to match new structure):
   ```bash
   python manage.py loaddata backup.json
   ```

## Current Migration Status

The migrations have been created with data migration steps, but there's a conflict because:
- Old IntegerField columns (`course_id`, `university_id`, etc.) exist
- Django tries to create ForeignKey fields which also use `_id` suffix in the database
- This causes "duplicate column" errors

The migrations have been updated to:
1. Rename old columns to temporary names (`_old_course_id`)
2. Add new ForeignKey fields
3. Migrate data from old columns to new ForeignKey fields
4. Remove old columns

However, if you're in development, **Option 1 (fresh start) is recommended**.

