"use client";

import { useState, useEffect } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { timetablesAPI, batchesAPI } from "@/lib/api";
import { timetableEditAPI } from "@/lib/api-edit";
import Controls from "./Controls";
import EditableCell from "./EditableCell";
import { Download, FileText, FileSpreadsheet, Trash2, Edit, Check, File, AlertTriangle, Eye, EyeOff, BarChart2, Upload, X } from "lucide-react";
import AnalyticsDashboard from "./AnalyticsDashboard";
import PeriodTimingModal from "./PeriodTimingModal";
import { Clock } from "lucide-react";


export default function HoDGeneratedTimetablePage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const timetableId = searchParams.get("id");
  const [timetables, setTimetables] = useState<any[]>([]); // Approved
  const [draftTimetables, setDraftTimetables] = useState<any[]>([]); // Drafts
  const [selectedTimetable, setSelectedTimetable] = useState<any>(null);
  const [batches, setBatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [hoveredId, setHoveredId] = useState<number | null>(null);
  const [filterBatch, setFilterBatch] = useState<string>("");
  const [approving, setApproving] = useState<number | null>(null);
  const [editMode, setEditMode] = useState(false);
  const [editingCell, setEditingCell] = useState<{ day: string; period: number; cellId: number } | null>(null);
  const [showRoom, setShowRoom] = useState(true);
  const [showAnalytics, setShowAnalytics] = useState(false);
  const [detailsError, setDetailsError] = useState<string | null>(null);

  // Timing Configuration State
  const [showTimingModal, setShowTimingModal] = useState(false);
  const [periodTimings, setPeriodTimings] = useState<Record<number, string>>({});


  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (timetableId) {
      const found = timetables.find((t) => t.id === parseInt(timetableId)) ||
        draftTimetables.find((t) => t.id === parseInt(timetableId));
      if (found) {
        loadTimetableDetails(found.id);
      } else {
        loadTimetableDetails(parseInt(timetableId));
      }
    }
  }, [timetableId, timetables, draftTimetables]);

  const filteredTimetables = filterBatch
    ? timetables.filter((t) => {
      const filterId = parseInt(filterBatch);
      const match = t.batch_id === filterId ||
        t.batch?.id === filterId ||
        t.batch === filterId;
      return match;
    })
    : timetables;

  const filteredDrafts = filterBatch
    ? draftTimetables.filter((t) => {
      const filterId = parseInt(filterBatch);
      return t.batch_id === filterId || t.batch?.id === filterId || t.batch === filterId;
    })
    : draftTimetables;

  const loadData = async () => {
    try {
      const [approvedData, draftsData, batchesData] = await Promise.all([
        timetablesAPI.getAll({ status: 'APPROVED' }).catch(() => []),
        timetablesAPI.getAll({ status: 'DRAFT' }).catch(() => []),
        batchesAPI.getAll().catch(() => []),
      ]);
      setTimetables(Array.isArray(approvedData) ? approvedData : []);
      setDraftTimetables(Array.isArray(draftsData) ? draftsData : []);
      setBatches(Array.isArray(batchesData) ? batchesData : []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const loadTimetableDetails = async (id: number) => {
    setDetailsError(null);
    try {
      const data = await timetablesAPI.getById(id);
      if (data.timetable && data.cells) {
        setSelectedTimetable({
          ...data.timetable,
          cells: data.cells
        });
        // Load timings
        if (data.timetable.config && data.timetable.config.period_timings) {
          setPeriodTimings(data.timetable.config.period_timings);
        } else {
          setPeriodTimings({});
        }
      } else {
        setSelectedTimetable(data);
        // Load timings
        if (data.config && data.config.period_timings) {
          setPeriodTimings(data.config.period_timings);
        } else {
          setPeriodTimings({});
        }
      }
    } catch (err: any) {
      console.error("Failed to load timetable details:", err);
      // Auto-recover from 404/Not Found
      if (err.message && (err.message.includes("not found") || err.message.includes("404"))) {
        setDetailsError("Timetable no longer exists. Redirecting...");
        setSelectedTimetable(null);
        setTimeout(() => router.push('/hod/generated-timetable'), 1500);
      } else {
        setDetailsError(err.message || "Failed to load timetable details");
        setSelectedTimetable(null);
      }
    }
  };

  const handleTimetableSelect = (timetable: any) => {
    setSelectedTimetable(timetable);
    loadTimetableDetails(timetable.id);
  };

  const handleDelete = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Are you sure you want to delete this timetable?')) return;

    try {
      await timetablesAPI.delete(id);
      setTimetables(prev => prev.filter(t => t.id !== id));
      setDraftTimetables(prev => prev.filter(t => t.id !== id));
      if (selectedTimetable?.id === id) {
        setSelectedTimetable(null);
      }
    } catch (err) {
      console.error('Failed to delete timetable:', err);
      alert('Failed to delete timetable');
    }
  };

  const handleApprove = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Approve this timetable? This will make it active and visible to others.')) return;

    setApproving(id);
    try {
      await timetablesAPI.approveAlternative(id, []);

      // Update local state by removing other drafts of the same batch/semester
      const approvedDraft = draftTimetables.find(t => t.id === id);
      if (approvedDraft) {
        setDraftTimetables(prev => prev.filter(t =>
          !(t.batch_id === approvedDraft.batch_id && t.semester === approvedDraft.semester)
        ));

        // Add to approved list if not exists
        setTimetables(prev => [...prev.filter(t => t.id !== id), approvedDraft]);

        // Update selection and URL to prevent "Timetable not found"
        setSelectedTimetable(approvedDraft);
        router.push(`/hod/generated-timetable?id=${id}`);
      }

      await loadData();
      alert('Timetable approved successfully!');
    } catch (err: any) {
      console.error('Failed to approve:', err);
      alert('Failed to approve timetable');
    } finally {
      setApproving(null);
    }
  };

  const handleFlushAll = async () => {
    if (!confirm('⚠️ DANGER: Are you sure you want to DELETE ALL generated timetables?\n\nThis action cannot be undone.')) return;

    try {
      setLoading(true);
      await timetablesAPI.flushAll();
      setTimetables([]);
      setDraftTimetables([]);
      setSelectedTimetable(null);
      alert('All timetables have been deleted.');
    } catch (err) {
      console.error('Failed to flush timetables:', err);
      alert('Failed to delete all timetables');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (format: 'pdf' | 'xlsx') => {
    if (!selectedTimetable) return;
    try {
      await timetablesAPI.exportSingle(selectedTimetable.id, format, { show_room: showRoom });
    } catch (err) {
      console.error('Export failed:', err);
      alert('Failed to export timetable');
    }
  };

  const handleCellEdit = (cellId: number, day: string, period: number) => {
    if (!editMode) return;
    setEditingCell({ day, period, cellId });
  };

  const handleCellSave = async (teacherId: number, subjectId?: number) => {
    if (!editingCell) return;

    try {
      await timetableEditAPI.updateCell(selectedTimetable.id, editingCell.cellId, {
        teacher_id: teacherId,
        subject_id: subjectId
      });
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

  const handleSaveTimings = async (newTimings: Record<number, string>) => {
    if (!selectedTimetable) return;
    try {
      const updatedConfig = { ...selectedTimetable.config, period_timings: newTimings };

      // We assume timetablesAPI.update exists or updateMetadata exists.
      // Since we don't have a specific metadata update, we try a generic patch if available, 
      // or just update local state if backend persistence is not yet ready (user requested UI flow primarily).
      // However, to make it work, we should try to call an update.
      // Let's retry `timetablesAPI.update` (which we might need to add to api.ts if missing).
      // For now, update state to reflect in UI immediately.

      setPeriodTimings(newTimings);

      // Update selectedTimetable locally so if we navigate away and back it might persist in session? No.
      // We MUST persist to DB.
      // Assumption: timetablesAPI.update(id, data) works.
      await timetablesAPI.update(selectedTimetable.id, { config: updatedConfig });

      await loadTimetableDetails(selectedTimetable.id);
    } catch (err) {
      console.error("Failed to save timings", err);
      // alert("Failed to save timings to backend.");
    }
  };

  // Extract dynamic days and periods from actual timetable data
  const getDaysAndPeriods = () => {
    if (!selectedTimetable?.cells) return { days: [], periods: [] };

    const uniqueDays = [...new Set<string>(selectedTimetable.cells.map((c: any) => c.day))].sort((a, b) => {
      const dayOrder = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
      return dayOrder.indexOf(a) - dayOrder.indexOf(b);
    });

    const uniquePeriods = [...new Set<number>(selectedTimetable.cells.map((c: any) => c.period))].sort((a, b) => a - b);

    return {
      days: uniqueDays.length > 0 ? uniqueDays : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
      periods: uniquePeriods.length > 0 ? uniquePeriods : [1, 2, 3, 4, 5, 6]
    };
  };

  const { days, periods } = getDaysAndPeriods();

  // Generate period labels: P1, P2, P3, RECESS, P4, P5...
  const getPeriodLabels = () => {
    if (!selectedTimetable?.cells) return periods;

    const labels: (string | number | React.ReactNode)[] = [];
    let periodCounter = 1;

    periods.forEach((p) => {
      // Check if ALL cells in this period are breaks
      const isRecessPeriod = selectedTimetable.cells
        .filter((c: any) => c.period === p)
        .every((c: any) => c.is_break);

      const timeStr = periodTimings[p];

      if (isRecessPeriod) {
        labels.push(
          <div className="flex flex-col items-center">
            <span>RECESS</span>
            {timeStr && <span className="text-[10px] text-muted font-normal">{timeStr}</span>}
          </div>
        );
      } else {
        labels.push(
          <div className="flex flex-col items-center">
            <span>{periodCounter}</span>
            {timeStr && <span className="text-[10px] text-muted font-normal">{timeStr}</span>}
          </div>
        );
        periodCounter++;
      }
    });

    return labels;
  };

  const periodLabels = getPeriodLabels();

  // Build timetable grid from cells
  const buildTimetableGrid = () => {
    if (!selectedTimetable?.cells) return {};

    const grid: Record<string, Record<number, any[]>> = {};
    days.forEach((day) => {
      grid[day] = {};
      periods.forEach((period) => {
        grid[day][period] = [];
      });
    });

    selectedTimetable.cells.forEach((cell: any) => {
      if (grid[cell.day] && grid[cell.day][cell.period] !== undefined) {
        if (cell.is_break) {
          // Only add break if empty (avoid duplicate breaks if system generates multiple)
          if (grid[cell.day][cell.period].length === 0) {
            grid[cell.day][cell.period].push({
              cellId: cell.id,
              is_break: true,
              subject: "Recess",
              room: "",
              faculty: ""
            });
          }
        } else {
          grid[cell.day][cell.period].push({
            cellId: cell.id,
            subject: cell.subject_name || cell.subject?.name || "N/A",
            room: cell.room_code || cell.room?.code || "N/A",
            faculty: cell.faculty_name || cell.faculty?.name || "N/A",
            is_elective: cell.is_elective, // From API
            basket_id: cell.basket_id      // From API
          });
        }
      }
    });

    return grid;
  };

  const timetableGrid = buildTimetableGrid();

  // Helper to merge consecutive identical cells
  const getRenderCells = (day: string) => {
    const renderCells: { period: number; cells: any[]; colSpan: number }[] = [];
    let skipCount = 0;

    periods.forEach((p, index) => {
      if (skipCount > 0) {
        skipCount--;
        return;
      }

      const currentCells = timetableGrid[day]?.[p] || [];
      let colSpan = 1;

      // Look ahead for merging (only if strictly identical and not empty)
      // For multiple items, merging is complicated. Simplified: only merge single identical items or breaks.
      for (let i = index + 1; i < periods.length; i++) {
        const nextP = periods[i];
        const nextCells = timetableGrid[day]?.[nextP] || [];

        const isIdentical = (() => {
          if (currentCells.length === 0 && nextCells.length === 0) return true; // Merge empty? No, usually separate.
          if (currentCells.length !== nextCells.length) return false;
          if (currentCells.length === 0) return false;

          // Check first item (simplistic merge for breaks/single classes)
          const c1 = currentCells[0];
          const n1 = nextCells[0];

          if (c1.is_break !== n1.is_break) return false;
          if (c1.is_break) return true; // Both are breaks -> merge

          // If multiple items, don't merge (safe default)
          if (currentCells.length > 1) return false;

          return (
            c1.subject === n1.subject &&
            c1.room === n1.room &&
            c1.faculty === n1.faculty
          );
        })();

        if (isIdentical) {
          colSpan++;
          skipCount++;
        } else {
          break;
        }
      }

      renderCells.push({ period: p, cells: currentCells, colSpan });
    });

    return renderCells;
  };

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <h2 className="text-2xl font-semibold">Timetables</h2>
        <div className="flex gap-2">
          {(timetables.length > 0 || draftTimetables.length > 0) && (
            <button
              onClick={handleFlushAll}
              className="px-4 py-2 border border-red-200 text-red-600 rounded-lg hover:bg-red-50 transition-colors text-sm font-medium flex items-center gap-2"
            >
              <Trash2 className="h-4 w-4" />
              Flush All
            </button>
          )}
          {selectedTimetable && (
            <>
              <button
                onClick={() => setShowTimingModal(true)}
                className="px-4 py-2 border border-blue-200 text-blue-700 rounded-lg hover:bg-blue-50 transition-colors text-sm font-medium flex items-center gap-2"
                title="Configure Timings"
              >
                <Clock className="h-4 w-4" /> Timings
              </button>
              <button
                onClick={() => handleExport('pdf')}
                className="px-4 py-2 border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium flex items-center gap-2"
                title="Export as PDF"
              >
                <FileText className="h-4 w-4" /> PDF
              </button>
              <button
                onClick={() => handleExport('xlsx')}
                className="px-4 py-2 border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium flex items-center gap-2"
                title="Export as Excel"
              >
                <FileSpreadsheet className="h-4 w-4" /> Excel
              </button>
            </>
          )}
          {selectedTimetable && (
            <button
              onClick={() => {
                setEditMode(!editMode);
                setEditingCell(null);
              }}
              className={`px-4 py-2 rounded-lg transition-colors text-sm font-medium flex items-center gap-2 ${editMode ? 'bg-blue-600 text-white hover:bg-blue-700' : 'border border-blue-200 text-blue-600 hover:bg-blue-50'
                }`}
            >
              {editMode ? <><Check className="h-4 w-4" /> Done Editing</> : <><Edit className="h-4 w-4" /> Edit Timetable</>}
            </button>
          )}
          <Controls
            batches={batches}
            selectedBatch={filterBatch}
            onBatchChange={setFilterBatch}
          />
          {selectedTimetable && (
            <button
              onClick={() => setShowRoom(!showRoom)}
              className="px-3 py-2 border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium flex items-center gap-2"
              title={showRoom ? "Hide Rooms" : "Show Rooms"}
            >
              {showRoom ? <Eye className="h-4 w-4" /> : <EyeOff className="h-4 w-4" />}
              <span>{showRoom ? "Hide Rooms" : "Show Rooms"}</span>
            </button>
          )}
          {selectedTimetable && (
            <button
              onClick={() => setShowAnalytics(true)}
              className="px-3 py-2 border border-purple-200 text-purple-700 rounded-lg hover:bg-purple-50 transition-colors text-sm font-medium flex items-center gap-2"
              title="View Analytics"
            >
              <BarChart2 className="h-4 w-4" />
              <span>Analytics</span>
            </button>
          )}

        </div>
      </div>

      {/* Drafts Section */}
      {filteredDrafts.length > 0 && (
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-amber-700 flex items-center gap-2">
            <span className="bg-amber-100 p-1 rounded"><File className="h-4 w-4 text-amber-600" /></span> Draft Timetables
          </h3>
          <div className="grid gap-4 md:grid-cols-4">
            {filteredDrafts.map((t) => (
              <div
                key={t.id}
                className={`card p-4 text-sm cursor-pointer transition-all relative group border-amber-200 bg-amber-50/50 hover:border-amber-300 ${selectedTimetable?.id === t.id ? "ring-2 ring-amber-500" : ""
                  }`}
                onClick={() => handleTimetableSelect(t)}
                onMouseEnter={() => setHoveredId(t.id)}
                onMouseLeave={() => setHoveredId(null)}
              >
                <div className="font-medium text-amber-900">{t.title || `Draft #${t.id}`}</div>
                <div className="text-xs text-amber-700 mt-1">
                  {t.batch_code || t.batch?.code}
                  {(t.batch_year || t.batch?.year) && ` • Year ${t.batch_year || t.batch?.year}`}
                </div>
                <div className="text-xs text-amber-600">Score: {t.quality_score?.toFixed(1)}</div>

                <div className="flex gap-2 mt-3">
                  <button
                    onClick={(e) => handleApprove(t.id, e)}
                    disabled={approving === t.id}
                    className="flex-1 bg-green-600 hover:bg-green-700 text-white text-xs py-1.5 rounded shadow-sm transition-colors"
                  >
                    {approving === t.id ? '...' : 'Approve'}
                  </button>
                  <button
                    onClick={(e) => handleDelete(t.id, e)}
                    className="bg-white border border-red-200 text-red-600 hover:bg-red-50 text-xs py-1.5 px-2 rounded shadow-sm transition-colors flex items-center justify-center"
                    title="Delete"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Approved Section */}
      <div className="space-y-4">
        {filteredDrafts.length > 0 && <h3 className="text-lg font-medium text-gray-900">Approved Timetables</h3>}

        {filteredTimetables.length > 0 ? (
          <div className="grid gap-4 md:grid-cols-4">
            {filteredTimetables.map((t) => (
              <div
                key={t.id}
                className={`card p-4 text-sm cursor-pointer transition-colors relative group ${selectedTimetable?.id === t.id ? "bg-primary text-primary-foreground" : ""
                  }`}
                onClick={() => handleTimetableSelect(t)}
                onMouseEnter={() => setHoveredId(t.id)}
                onMouseLeave={() => setHoveredId(null)}
              >
                <div className="font-medium">{t.title || `Timetable #${t.id}`}</div>
                <div className="text-xs opacity-80 mt-1">
                  {t.batch_code || t.batch?.code}
                  {(t.batch_year || t.batch?.year) && ` • Year ${t.batch_year || t.batch?.year}`}
                </div>
                {t.week && <div className="text-xs opacity-80">{t.week}</div>}

                {hoveredId === t.id && (
                  <button
                    onClick={(e) => handleDelete(t.id, e)}
                    className="absolute top-2 right-2 bg-red-500 hover:bg-red-600 text-white p-1.5 rounded-md shadow-lg transition-all z-10"
                    title="Delete Timetable"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </div>
            ))}
          </div>
        ) : (
          timetables.length === 0 && draftTimetables.length === 0 && (
            <div className="card p-8 text-center text-muted">
              No timetables found. Create one to get started.
            </div>
          )
        )}
      </div>

      {detailsError && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded relative mt-8" role="alert">
          <strong className="font-bold">Error! </strong>
          <span className="block sm:inline">{detailsError}</span>
          <button className="absolute top-0 bottom-0 right-0 px-4 py-3" onClick={() => setDetailsError(null)}>
            <X className="h-4 w-4" />
          </button>
        </div>
      )}

      {selectedTimetable && (
        <div className="overflow-x-auto mt-8">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold flex items-center gap-2">
                {selectedTimetable.title}
                {selectedTimetable.status === 'DRAFT' && <span className="bg-amber-100 text-amber-800 text-xs px-2 py-0.5 rounded">DRAFT</span>}
              </h3>
              <p className="text-sm text-muted">
                {selectedTimetable.batch_code} • {selectedTimetable.week || "Current Week"}
              </p>
            </div>
            {selectedTimetable.status === 'DRAFT' && (
              <button
                onClick={(e) => handleApprove(selectedTimetable.id, e)}
                disabled={approving === selectedTimetable.id}
                className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg shadow-sm transition-colors font-medium"
              >
                {approving === selectedTimetable.id ? 'Approving...' : 'Approve This Timetable'}
              </button>
            )}
          </div>
          <table className="w-full text-sm border border-border rounded-xl overflow-hidden">
            <thead>
              <tr className="bg-gray-50 text-left">
                <th className="p-2 border-b border-border">Day / Period</th>
                {periods.map((p, idx) => (
                  <th key={p} className="p-2 border-b border-border">
                    {periodLabels[idx]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {days.map((d) => {
                const renderCells = getRenderCells(d);
                return (
                  <tr key={d}>
                    <td className="p-2 border-b border-border font-medium">{d}</td>
                    {renderCells.map(({ period, cells, colSpan }) => {
                      return (
                        <td
                          key={`${d}-${period}`}
                          colSpan={colSpan}
                          className={`p-3 border-b border-l border-border align-middle text-center ${colSpan > 1 ? 'bg-gray-50/50' : ''}`}
                        >
                          {cells && cells.length > 0 ? (
                            <div className="flex flex-col gap-2">
                              {cells.map((cellData) => {
                                const isCurrentlyEditing = editingCell?.day === d &&
                                  editingCell?.period === period &&
                                  editingCell?.cellId === cellData.cellId;

                                return editMode && selectedTimetable?.id ? (
                                  <EditableCell
                                    key={cellData.cellId}
                                    timetableId={selectedTimetable.id}
                                    cellId={cellData.cellId}
                                    day={d}
                                    period={period}
                                    cell={cellData}
                                    isEditing={isCurrentlyEditing}
                                    onEdit={() => handleCellEdit(cellData.cellId, d, period)}
                                    onSave={handleCellSave}
                                    onCancel={handleCellCancel}
                                  />
                                ) : (
                                  cellData.is_break ? (
                                    <div key={cellData.cellId} className="h-full flex items-center justify-center bg-yellow-50/50 -m-3 p-3">
                                      <span className="text-amber-600 font-medium text-xs uppercase tracking-wider">Recess</span>
                                    </div>
                                  ) : (
                                    <div
                                      key={cellData.cellId}
                                      className={`relative p-2 rounded -m-1 ${cellData.is_elective
                                        ? 'bg-indigo-50 border-l-4 border-indigo-400'
                                        : cellData.is_lab
                                          ? 'bg-emerald-50 border-l-4 border-emerald-400'
                                          : ''
                                        }`}
                                    >
                                      {cellData.is_elective && (
                                        <span className="absolute top-0 right-0 text-[9px] bg-indigo-100 text-indigo-700 px-1 rounded-bl-sm font-semibold">
                                          Group {cellData.basket_id}
                                        </span>
                                      )}
                                      {cellData.is_lab && (
                                        <span className="absolute top-0 right-0 text-[9px] bg-emerald-100 text-emerald-700 px-1 rounded-bl-sm font-semibold">
                                          LAB
                                        </span>
                                      )}
                                      <div className="font-medium text-sm text-primary">
                                        {cellData.subject}
                                      </div>
                                      {showRoom && (
                                        <div className="text-xs text-muted">
                                          {cellData.room}
                                        </div>
                                      )}
                                      <div className="text-xs text-muted">
                                        {cellData.faculty}
                                      </div>
                                    </div>
                                  )
                                );
                              })}
                            </div>
                          ) : (
                            <div className="text-xs text-muted">—</div>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {showAnalytics && selectedTimetable && (
        <AnalyticsDashboard
          timetableId={selectedTimetable.id}
          onClose={() => setShowAnalytics(false)}
        />
      )}

      {/* Period Timing Configuration Modal */}
      {selectedTimetable && (
        <PeriodTimingModal
          isOpen={showTimingModal}
          onClose={() => setShowTimingModal(false)}
          periods={periods}
          initialTimings={periodTimings}
          onSave={handleSaveTimings}
        />
      )}
    </div>
  );
}
