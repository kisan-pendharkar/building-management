import { useState } from 'react'
import {
  DataGrid,
  GridColDef,
  GridRowParams,
  GridToolbarContainer,
  GridPaginationModel,
} from '@mui/x-data-grid'
import {
  Box,
  Button,
  TextField,
  InputAdornment,
  Typography,
  Stack,
  Paper,
} from '@mui/material'
import SearchIcon from '@mui/icons-material/Search'
import AddIcon from '@mui/icons-material/Add'
import FileDownloadIcon from '@mui/icons-material/FileDownload'
import TableChartIcon from '@mui/icons-material/TableChart'
import GridOnIcon from '@mui/icons-material/GridOn'

interface DataTableProps {
  columns: GridColDef[]
  rows: Record<string, unknown>[]
  loading?: boolean
  total?: number
  page?: number
  pageSize?: number
  onPageChange?: (page: number) => void
  onPageSizeChange?: (size: number) => void
  onRowClick?: (params: GridRowParams) => void
  searchValue?: string
  onSearchChange?: (value: string) => void
  onAdd?: () => void
  addLabel?: string
  onExportExcel?: () => void
  onExportCSV?: () => void
  hideToolbar?: boolean
  emptyMessage?: string
  checkboxSelection?: boolean
  disableRowSelectionOnClick?: boolean
}

const DataTable = ({
  columns,
  rows,
  loading = false,
  total,
  page = 0,
  pageSize = 25,
  onPageChange,
  onPageSizeChange,
  onRowClick,
  searchValue = '',
  onSearchChange,
  onAdd,
  addLabel = 'Add New',
  onExportExcel,
  onExportCSV,
  hideToolbar = false,
  emptyMessage = 'No records found',
  checkboxSelection = false,
  disableRowSelectionOnClick = true,
}: DataTableProps) => {
  const [paginationModel, setPaginationModel] = useState<GridPaginationModel>({
    page,
    pageSize,
  })

  const handlePaginationChange = (model: GridPaginationModel) => {
    setPaginationModel(model)
    if (model.page !== page) onPageChange?.(model.page)
    if (model.pageSize !== pageSize) onPageSizeChange?.(model.pageSize)
  }

  const CustomToolbar = () => (
    <GridToolbarContainer sx={{ p: 2, pb: 1, gap: 1, flexWrap: 'wrap' }}>
      {onSearchChange && (
        <TextField
          size="small"
          placeholder="Search..."
          value={searchValue}
          onChange={(e) => onSearchChange(e.target.value)}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <SearchIcon fontSize="small" color="action" />
              </InputAdornment>
            ),
          }}
          sx={{ minWidth: 220 }}
        />
      )}
      <Box sx={{ flexGrow: 1 }} />
      <Stack direction="row" spacing={1}>
        {onExportCSV && (
          <Button
            size="small"
            startIcon={<TableChartIcon />}
            onClick={onExportCSV}
            variant="outlined"
          >
            CSV
          </Button>
        )}
        {onExportExcel && (
          <Button
            size="small"
            startIcon={<GridOnIcon />}
            onClick={onExportExcel}
            variant="outlined"
          >
            Excel
          </Button>
        )}
        {onAdd && (
          <Button size="small" startIcon={<AddIcon />} onClick={onAdd} variant="contained">
            {addLabel}
          </Button>
        )}
      </Stack>
    </GridToolbarContainer>
  )

  return (
    <Paper elevation={0} sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
      <DataGrid
        rows={rows}
        columns={columns}
        loading={loading}
        rowCount={total ?? rows.length}
        paginationMode={total !== undefined ? 'server' : 'client'}
        paginationModel={paginationModel}
        onPaginationModelChange={handlePaginationChange}
        pageSizeOptions={[10, 25, 50, 100]}
        onRowClick={onRowClick}
        checkboxSelection={checkboxSelection}
        disableRowSelectionOnClick={disableRowSelectionOnClick}
        autoHeight
        slots={{
          toolbar: hideToolbar ? undefined : CustomToolbar,
          noRowsOverlay: () => (
            <Box
              sx={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                height: '100%',
                gap: 1,
                py: 6,
              }}
            >
              <FileDownloadIcon sx={{ fontSize: 48, color: 'text.disabled' }} />
              <Typography variant="body1" color="text.secondary">
                {emptyMessage}
              </Typography>
            </Box>
          ),
        }}
        sx={{
          border: 'none',
          '& .MuiDataGrid-columnHeaders': {
            bgcolor: 'grey.50',
            borderBottom: '1px solid',
            borderColor: 'divider',
          },
          '& .MuiDataGrid-columnHeaderTitle': {
            fontWeight: 600,
            fontSize: 13,
          },
          '& .MuiDataGrid-row': {
            cursor: onRowClick ? 'pointer' : 'default',
            '&:hover': {
              bgcolor: 'action.hover',
            },
          },
          '& .MuiDataGrid-cell': {
            fontSize: 13,
          },
          '& .MuiDataGrid-footerContainer': {
            borderTop: '1px solid',
            borderColor: 'divider',
          },
        }}
      />
    </Paper>
  )
}

export default DataTable
