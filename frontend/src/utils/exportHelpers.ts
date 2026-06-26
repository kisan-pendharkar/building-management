import * as XLSX from 'xlsx'
import { saveAs } from 'file-saver'

export const exportToExcel = (
  data: Record<string, unknown>[],
  filename: string,
  sheetName: string = 'Sheet1',
): void => {
  const worksheet = XLSX.utils.json_to_sheet(data)
  const workbook = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(workbook, worksheet, sheetName)

  const wbout = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' })
  const blob = new Blob([wbout], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
  saveAs(blob, filename.endsWith('.xlsx') ? filename : `${filename}.xlsx`)
}

export const exportToCSV = (data: Record<string, unknown>[], filename: string): void => {
  if (!data || data.length === 0) return

  const headers = Object.keys(data[0])
  const csvRows = [
    headers.join(','),
    ...data.map((row) =>
      headers
        .map((header) => {
          const value = row[header]
          const stringValue = value === null || value === undefined ? '' : String(value)
          return stringValue.includes(',') || stringValue.includes('"') || stringValue.includes('\n')
            ? `"${stringValue.replace(/"/g, '""')}"`
            : stringValue
        })
        .join(','),
    ),
  ]

  const csvContent = csvRows.join('\n')
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  saveAs(blob, filename.endsWith('.csv') ? filename : `${filename}.csv`)
}

export const downloadFile = (blob: Blob, filename: string): void => {
  saveAs(blob, filename)
}

export const prepareTableDataForExport = <T extends Record<string, unknown>>(
  data: T[],
  columnMap: Record<string, string>,
): Record<string, unknown>[] => {
  return data.map((row) => {
    const exportRow: Record<string, unknown> = {}
    Object.entries(columnMap).forEach(([key, label]) => {
      exportRow[label] = row[key] !== undefined ? row[key] : ''
    })
    return exportRow
  })
}
