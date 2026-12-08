import { bff } from "./api";
import { Page } from "./groups";

export type ScheduleSet = "upcoming" | "done";
export type AgendaSpan = "day" | "week" | "month";
export type AgendaView = "summary" | "full";
export type VisitArea = "Bath and groom" | "Clinic" | "Pet shop";

export type Appointment = {
  id: number;
  visit_type_id: number;
  visit_type_status_id: number;
  professional_id: number;
  client_id: number;
  animal_id: number;
  appointment_date: string;
  start_time: string;
  duration_minutes: number;
  recurring: boolean;
  schedule_set: ScheduleSet;
  client_phone: string;
  animal_breed: string | null;
  active_packages: unknown[];
};

export type AppointmentWrite = {
  visit_type_id: number;
  duration_minutes: number;
  appointment_date: string;
  professional_id: number;
  start_time: string;
  visit_type_status_id: number;
  client_name?: string | null;
  chart_number?: string | null;
  animal_id: number;
  recurring: boolean;
  schedule_set: ScheduleSet;
};

export type AppointmentQuery = {
  span: AgendaSpan;
  on: string;
  set: ScheduleSet;
  view: AgendaView;
};

export type VisitType = {
  id: number;
  name: string;
  agenda_flow: string | null;
  attendance_model: string | null;
  areas: string[];
  statuses: string[];
  status_ids: number[];
};

export type VisitTypeInput = {
  name: string;
  agenda_flow?: string | null;
  attendance_model?: string | null;
  areas: VisitArea[];
  statuses: string[];
};

export type AgendaSettingDay = {
  day_label: string;
  start_time: string;
  end_time: string;
};

export type AgendaSetting = {
  id: number;
  description: string;
  recurring_block: string | null;
  interval: string | null;
  days: AgendaSettingDay[];
  user_ids: number[];
};

export type AgendaSettingInput = {
  description: string;
  recurring_block?: string | null;
  interval?: string | null;
  days: AgendaSettingDay[];
  user_ids: number[];
};

export type ShiftScale = {
  year: number;
  month: number;
  confirmed: boolean;
  confirmed_at: string | null;
};

export const AgendaApi = {
  listAppointments: async (query: AppointmentQuery) => {
    const { data } = await bff.get<Page<Appointment>>("/v1/appointments/", {
      params: { ...query, limit: 100 },
    });
    return data;
  },
  getAppointment: async (id: number) => {
    const { data } = await bff.get<Appointment>(`/v1/appointments/${id}`);
    return data;
  },
  createAppointment: async (body: AppointmentWrite) => {
    const { data } = await bff.post<Appointment>("/v1/appointments/", body);
    return data;
  },
  updateAppointment: async (id: number, body: AppointmentWrite) => {
    const { data } = await bff.put<Appointment>(`/v1/appointments/${id}`, body);
    return data;
  },
  deleteAppointment: async (id: number) => {
    await bff.delete(`/v1/appointments/${id}`);
  },
  listVisitTypes: async () => {
    const { data } = await bff.get<Page<VisitType>>("/v1/visit-types/", {
      params: { limit: 100 },
    });
    return data.results;
  },
  createVisitType: async (body: VisitTypeInput) => {
    const { data } = await bff.post<VisitType>("/v1/visit-types/", body);
    return data;
  },
  listSettings: async () => {
    const { data } = await bff.get<Page<AgendaSetting>>("/v1/agenda-settings/", {
      params: { limit: 100 },
    });
    return data.results;
  },
  createSetting: async (body: AgendaSettingInput) => {
    const { data } = await bff.post<AgendaSetting>("/v1/agenda-settings/", body);
    return data;
  },
  getShiftScale: async (year: number, month: number) => {
    const { data } = await bff.get<ShiftScale>(`/v1/shift-scale/${year}/${month}`);
    return data;
  },
  confirmShiftScale: async (year: number, month: number) => {
    const { data } = await bff.post<ShiftScale>(
      `/v1/shift-scale/${year}/${month}/confirmation`,
    );
    return data;
  },
};
