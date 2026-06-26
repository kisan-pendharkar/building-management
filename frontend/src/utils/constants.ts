export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'
export const APP_NAME = import.meta.env.VITE_APP_NAME || 'Building Management System'
export const APP_VERSION = import.meta.env.VITE_APP_VERSION || '1.0.0'

export const PAGE_SIZES = [10, 25, 50, 100]

export const EXPENSE_CATEGORIES = [
  { value: 'maintenance', label: 'Maintenance' },
  { value: 'utilities', label: 'Utilities' },
  { value: 'security', label: 'Security' },
  { value: 'cleaning', label: 'Cleaning' },
  { value: 'repairs', label: 'Repairs' },
  { value: 'salary', label: 'Salary' },
  { value: 'insurance', label: 'Insurance' },
  { value: 'taxes', label: 'Taxes' },
  { value: 'miscellaneous', label: 'Miscellaneous' },
]

export const INCOME_CATEGORIES = [
  { value: 'maintenance', label: 'Maintenance' },
  { value: 'rent', label: 'Rent' },
  { value: 'parking', label: 'Parking' },
  { value: 'amenity', label: 'Amenity' },
  { value: 'penalty', label: 'Penalty' },
  { value: 'other', label: 'Other' },
]

export const MAINTENANCE_TYPES = [
  { value: 'monthly', label: 'Monthly' },
  { value: 'quarterly', label: 'Quarterly' },
  { value: 'annual', label: 'Annual' },
  { value: 'special', label: 'Special' },
]

export const COMPLAINT_CATEGORIES = [
  { value: 'plumbing', label: 'Plumbing' },
  { value: 'electrical', label: 'Electrical' },
  { value: 'structural', label: 'Structural' },
  { value: 'security', label: 'Security' },
  { value: 'noise', label: 'Noise' },
  { value: 'cleanliness', label: 'Cleanliness' },
  { value: 'parking', label: 'Parking' },
  { value: 'elevator', label: 'Elevator' },
  { value: 'other', label: 'Other' },
]

export const COMPLAINT_PRIORITIES = [
  { value: 'low', label: 'Low' },
  { value: 'medium', label: 'Medium' },
  { value: 'high', label: 'High' },
  { value: 'urgent', label: 'Urgent' },
]

export const NOTICE_CATEGORIES = [
  { value: 'general', label: 'General' },
  { value: 'maintenance', label: 'Maintenance' },
  { value: 'meeting', label: 'Meeting' },
  { value: 'payment', label: 'Payment' },
  { value: 'rules', label: 'Rules & Regulations' },
  { value: 'emergency', label: 'Emergency' },
  { value: 'event', label: 'Event' },
]

export const STAFF_ROLES = [
  { value: 'security_guard', label: 'Security Guard' },
  { value: 'cleaner', label: 'Cleaner' },
  { value: 'plumber', label: 'Plumber' },
  { value: 'electrician', label: 'Electrician' },
  { value: 'lift_operator', label: 'Lift Operator' },
  { value: 'manager', label: 'Manager' },
  { value: 'accountant', label: 'Accountant' },
  { value: 'other', label: 'Other' },
]

export const VISITOR_PURPOSES = [
  { value: 'personal', label: 'Personal' },
  { value: 'delivery', label: 'Delivery' },
  { value: 'service', label: 'Service' },
  { value: 'official', label: 'Official' },
  { value: 'other', label: 'Other' },
]

export const AMENITIES = [
  'Gym',
  'Swimming Pool',
  'Parking',
  'Security',
  'Garden',
  'Clubhouse',
  'CCTV',
  'Power Backup',
  'Elevator',
  'Children Play Area',
  'Intercom',
  'Water Softener',
]

export const ID_PROOF_TYPES = [
  { value: 'aadhaar', label: 'Aadhaar Card' },
  { value: 'pan', label: 'PAN Card' },
  { value: 'passport', label: 'Passport' },
  { value: 'driving_license', label: 'Driving License' },
  { value: 'voter_id', label: 'Voter ID' },
]

export const MEMBER_TYPES = [
  { value: 'owner', label: 'Owner' },
  { value: 'tenant', label: 'Tenant' },
]

export const PARKING_SLOT_TYPES = [
  { value: 'two_wheeler', label: 'Two Wheeler' },
  { value: 'four_wheeler', label: 'Four Wheeler' },
  { value: 'handicapped', label: 'Handicapped' },
  { value: 'reserved', label: 'Reserved' },
]

export const ROLES = {
  SUPERADMIN: 'superadmin',
  ADMIN: 'admin',
  MANAGER: 'manager',
  MEMBER: 'member',
  STAFF: 'staff',
}

export const STATUS_COLORS: Record<string, string> = {
  active: '#2E7D32',
  paid: '#2E7D32',
  resolved: '#2E7D32',
  published: '#2E7D32',
  pending: '#F57C00',
  open: '#F57C00',
  in_progress: '#F57C00',
  overdue: '#C62828',
  rejected: '#C62828',
  closed: '#C62828',
  vacant: '#757575',
  draft: '#757575',
  inactive: '#757575',
}

export const MONTHS = [
  { value: 1, label: 'January' },
  { value: 2, label: 'February' },
  { value: 3, label: 'March' },
  { value: 4, label: 'April' },
  { value: 5, label: 'May' },
  { value: 6, label: 'June' },
  { value: 7, label: 'July' },
  { value: 8, label: 'August' },
  { value: 9, label: 'September' },
  { value: 10, label: 'October' },
  { value: 11, label: 'November' },
  { value: 12, label: 'December' },
]

export const FLAT_TYPES = [
  { value: '1BHK', label: '1 BHK' },
  { value: '2BHK', label: '2 BHK' },
  { value: '3BHK', label: '3 BHK' },
  { value: '4BHK', label: '4 BHK' },
  { value: 'studio', label: 'Studio' },
  { value: 'penthouse', label: 'Penthouse' },
  { value: 'duplex', label: 'Duplex' },
  { value: 'shop', label: 'Shop/Commercial' },
]
