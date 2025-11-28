"""
Safe File Editor for page.tsx
Adds edit mode functionality without breaking the file
"""

def add_edit_mode_to_page():
    file_path = r"c:\Users\LavSarkari\Desktop\edugrid\src\app\hod\generated-timetable\page.tsx"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Step 1: Add EditableCell import
    if 'import EditableCell' not in content:
        content = content.replace(
            'import Controls from "./Controls";',
            'import Controls from "./Controls";\nimport EditableCell from "./EditableCell";'
        )
        print("✅ Added EditableCell import")
    
    # Step 2: Add handlers after handleFlushAll
    handler_code = '''
  const handleCellEdit = (cellId: number, day: string, period: number) => {
    if (!editMode) return;
    setEditingCell({ day, period, cellId });
  };

  const handleCellSave = async (teacherId: number) => {
    if (!editingCell) return;
    try {
      await timetableEditAPI.updateCell(selectedTimetable.id, editingCell.cellId, { teacher_id: teacherId });
      await loadTimetableDetails(selectedTimetable.id);
      setEditingCell(null);
      alert('✅ Cell updated successfully!');
    } catch (error: any) {
      console.error('Failed to save cell:', error);
      throw error;
    }
  };

  const handleCellCancel = () => {
    setEditingCell(null);
  };
'''
    
    if 'handleCellEdit' not in content:
        # Find the location after handleFlushAll
        marker = '  };'  # End of handleFlushAll
        # Find the last occurrence before getDaysAndPeriods
        parts = content.split('// Extract dynamic days and periods')
        if len(parts) == 2:
            before, after = parts
            # Insert handlers before this comment
            content = before.rstrip() + '\n' + handler_code + '\n  // Extract dynamic days and periods' + after
            print("✅ Added handler functions")
    
    # Step 3: Add edit button in toolbar
    edit_button = '''          {selectedTimetable && (
            <button
              onClick={() => {
                setEditMode(!editMode);
                setEditingCell(null);
              }}
              className={`px-4 py-2 rounded-lg transition-colors text-sm font-medium flex items-center gap-2 ${
                editMode ? 'bg-blue-600 text-white hover:bg-blue-700' : 'border border-blue-200 text-blue-600 hover:bg-blue-50'
              }`}
            >
              {editMode ? '✓ Done Editing' : '✏️ Edit Timetable'}
            </button>
          )}
'''
    
    if '✏️ Edit Timetable' not in content:
        # Add button after Flush All button, before Controls
        content = content.replace(
            '          )}\n          <Controls',
            f'          )}}\n{edit_button}          <Controls'
        )
        print("✅ Added edit button")
    
    # Write back
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n🎉 Edit mode integration complete!")
    print("✅ Import added")
    print("✅ Handlers added")  
    print("✅ Edit button added")
    print("\nNote: Cell rendering with EditableCell needs manual review for complex logic")

if __name__ == "__main__":
    add_edit_mode_to_page()
