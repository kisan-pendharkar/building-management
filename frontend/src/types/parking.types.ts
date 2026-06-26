export type ParkingSlotType = 'two_wheeler' | 'four_wheeler' | 'handicapped' | 'reserved'
export type ParkingSlotStatus = 'available' | 'occupied' | 'reserved' | 'blocked'

export interface ParkingSlot {
  id: string
  building_id: string
  slot_number: string
  slot_type: ParkingSlotType
  floor: string | null
  status: ParkingSlotStatus
  monthly_charge: number
  current_allocation: ParkingAllocation | null
  created_at: string
  updated_at: string
}

export interface ParkingAllocation {
  id: string
  parking_slot_id: string
  slot_number: string
  flat_id: string
  flat_number: string
  member_id: string
  member_name: string
  vehicle_number: string
  vehicle_type: string
  start_date: string
  end_date: string | null
  monthly_charge: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ParkingAllocationRequest {
  parking_slot_id: string
  flat_id: string
  member_id: string
  vehicle_number: string
  vehicle_type: string
  start_date: string
  end_date?: string
}

export interface ParkingQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  slot_type?: ParkingSlotType
  status?: ParkingSlotStatus
  search?: string
}
