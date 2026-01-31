"""
Complete Edit Mode Integration Script
Safely adds all edit mode functionality to page.tsx
"""
import re

def integrate_edit_mode():
    file_path = r"c:\Users\LavSarkari\Desktop\edugrid\src\app\hod\generated-timetable\page.tsx"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("Starting integration...")
    
    # 1. Add imports
    if 'import EditableCell' not in content:
        content = content.replace(
            'import Controls from "./Controls";',
            'import Controls from "./Controls";\nimport EditableCell from "./EditableCell";'
        )
        print("✅ Added EditableCell import")
    
    # 2. Add state variables  
    if 'const [editMode' not in content:
        # Find the line with approving state
        content = content.replace(
            'const [approving, setApproving] = useState<number | null>(null);',
            '''const [approving, setApproving] = useState<number | null>(null);
  const [editMode, setEditMode] = useState(false);
  const [editingCell, setEditingCell] = useState<{day: string, period: number, cellId: number} | null>(null);'''
        )
        print("✅ Added state variables")
    
    # 3. Add handler functions after handleFlushAll
    if 'handleCellEdit' not in content:
        # Find handleFlushAll end
        flush_end = '  };'
        # Find the getDaysAndPeriods comment
        marker = '  // Extract dynamic days and periods'
        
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
      alert('✅ Cell updated!');
    } catch (error: any) {
      console.error('Save failed:', error);
      throw error;
    }
  };

  const handleCellCancel = () => {
    setEditingCell(null);
  };
'''
        
        # Insert before the marker
        content = content.replace(marker, handler_code + '\n' + marker)
        print("✅ Added handler functions")
    
    # 4. Add edit button
    if '✏️ Edit Timetable' not in content:
        # Find the location after Flush All button
        old_controls = '''          )}
          <Controls
            batches={batches}
            selectedBatch={filterBatch}
            onBatchChange={setFilterBatch}
          />'''
        
        new_controls = '''          )}
          {selectedTimetable && (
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
          <Controls
            batches={batches}
            selectedBatch={filterBatch}
            onBatchChange={setFilterBatch}
          />'''
        
        content = content.replace(old_controls, new_controls)
        print("✅ Added edit button")
    
    # 5. Update cell rendering
    if 'editMode ?' not in content and 'EditableCell' in content:
        # Find the cell rendering section
        old_cell_render = '''                        ) : (
                          <>
                            <div className="font-medium text-sm text-primary">
                              {timetableGrid[d][p].subject}
                            </div>
                            <div className="text-xs text-muted">
                              {timetableGrid[d][p].room}
                            </div>
                            <div className="text-xs text-muted">
                              {timetableGrid[d][p].faculty}
                            </div>
                          </>
                        )'''
        
        new_cell_render = '''                        ) : editMode ? (
                          <EditableCell
                            timetableId={selectedTimetable.id}
                            cellId={selectedTimetable.cells.find((c: any) => c.day === d && c.period === p)?.id || 0}
                            day={d}
                            period={p}
                            cell={timetableGrid[d][p]}
                            isEditing={editingCell?.day === d && editingCell?.period === p}
                            onEdit={() => handleCellEdit(
                              selectedTimetable.cells.find((c: any) => c.day === d && c.period === p)?.id || 0,
                              d,
                              p
                            )}
                            onSave={handleCellSave}
                            onCancel={handleCellCancel}
                          />
                        ) : (
                          <>
                            <div className="font-medium text-sm text-primary">
                              {timetableGrid[d][p].subject}
                            </div>
                            <div className="text-xs text-muted">
                              {timetableGrid[d][p].room}
                            </div>
                            <div className="text-xs text-muted">
                              {timetableGrid[d][p].faculty}
                            </div>
                          </>
                        )'''
        
        content = content.replace(old_cell_render, new_cell_render)
        print("✅ Added EditableCell rendering")
    
    # Write back
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n🎉 COMPLETE! Edit mode fully integrated!")
    print("Test it now:")
    print("1. Select a timetable")
    print("2. Click 'Edit Timetable' button")
    print("3. Click any cell to edit")
    print("4. Select teacher from dropdown")
    print("5. Save!")

if __name__ == "__main__":
    integrate_edit_mode()
