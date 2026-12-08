"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import InputField from "@/app/components/form/input-field";
import { fieldLabelClass, panelClass, selectClass } from "@/app/components/shell/chrome";
import { Button } from "@/app/components/ui/button";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/app/components/ui/form";
import { SchemaMessageTypes } from "@/app/utils/schema-message";
import { AgendaApi, Appointment, AppointmentWrite } from "@/app/service/endpoints/agenda";
import { PetsApi } from "@/app/service/endpoints/pets";
import { StaffApi } from "@/app/service/endpoints/staff";
import { TutorsApi } from "@/app/service/endpoints/tutors";
import { displayedProfessionalValue, professionalOptions } from "./professional-options";

const appointmentSchema = z
  .object({
    visit_type_id: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    visit_type_status_id: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    duration_minutes: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    appointment_date: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    professional_id: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    start_time: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    client_name: z.string(),
    chart_number: z.string(),
    animal_id: z.string().min(1, SchemaMessageTypes.REQUIRED_FIELD),
    recurring: z.boolean(),
    schedule_set: z.enum(["upcoming", "done"]),
  })
  .superRefine((values, ctx) => {
    const name = values.client_name.trim();
    const chart = values.chart_number.trim();
    if ((name === "") === (chart === "")) {
      ctx.addIssue({
        code: "custom",
        path: ["client_name"],
        message: "Informe o nome do cliente ou o número da ficha.",
      });
    }
  });

type AppointmentFormValues = z.infer<typeof appointmentSchema>;

const EMPTY: AppointmentFormValues = {
  visit_type_id: "",
  visit_type_status_id: "",
  duration_minutes: "30",
  appointment_date: "",
  professional_id: "",
  start_time: "",
  client_name: "",
  chart_number: "",
  animal_id: "",
  recurring: false,
  schedule_set: "upcoming",
};

export function toAppointmentWrite(values: AppointmentFormValues): AppointmentWrite {
  const name = values.client_name.trim();
  const chart = values.chart_number.trim();
  return {
    visit_type_id: Number(values.visit_type_id),
    visit_type_status_id: Number(values.visit_type_status_id),
    duration_minutes: Number(values.duration_minutes),
    appointment_date: values.appointment_date,
    professional_id: Number(values.professional_id),
    start_time: values.start_time,
    animal_id: Number(values.animal_id),
    recurring: values.recurring,
    schedule_set: values.schedule_set,
    ...(name ? { client_name: name } : { chart_number: chart }),
  };
}

function packagesText(packages: unknown[]): string {
  if (packages.length === 0) return "Nenhum pacote ativo.";
  return packages
    .map((item) => (typeof item === "string" ? item : JSON.stringify(item)))
    .join(", ");
}

export function AppointmentForm({
  initial,
  pending,
  error,
  payload,
  onSubmit,
  onRetry,
}: {
  initial?: Partial<AppointmentFormValues>;
  pending: boolean;
  error: string | null;
  payload: Appointment | null;
  onSubmit: (body: AppointmentWrite) => void;
  onRetry: () => void;
}) {
  const defaults = { ...EMPTY, ...initial };
  const form = useForm<AppointmentFormValues>({
    resolver: zodResolver(appointmentSchema),
    defaultValues: defaults,
  });
  const [visitTypeId, setVisitTypeId] = useState(defaults.visit_type_id);
  const [clientName, setClientName] = useState(defaults.client_name);
  const [animalId, setAnimalId] = useState(defaults.animal_id);
  const visitTypes = useQuery({
    queryKey: ["visit-types"],
    queryFn: AgendaApi.listVisitTypes,
  });
  const staff = useQuery({ queryKey: ["staff"], queryFn: StaffApi.list, retry: false });
  const savedProfessionalId = defaults.professional_id;
  const savedMissing =
    savedProfessionalId !== "" &&
    staff.isSuccess &&
    !staff.data.some((person) => String(person.id) === savedProfessionalId);
  const savedProfessional = useQuery({
    queryKey: ["staff", savedProfessionalId],
    queryFn: () => StaffApi.get(Number(savedProfessionalId)),
    enabled: savedMissing,
    retry: false,
  });
  const professionals = professionalOptions(
    staff.data ?? [],
    savedProfessional.data ?? null,
  );
  const tutors = useQuery({ queryKey: ["tutors", ""], queryFn: () => TutorsApi.list() });
  const selectedType = visitTypes.data?.find((item) => String(item.id) === visitTypeId);
  const statusOptions = (selectedType?.statuses ?? []).map((label, index) => ({
    label,
    id: selectedType?.status_ids[index],
  }));
  const named = clientName.trim().toLowerCase();
  const nameMatches = tutors.data?.filter((tutor) => tutor.name.toLowerCase() === named) ?? [];
  const tutor = nameMatches.length === 1 ? nameMatches[0] : undefined;
  const pets = useQuery({
    queryKey: ["pets", tutor?.id ?? null],
    queryFn: () => PetsApi.list(tutor?.id ?? 0),
    enabled: tutor !== undefined,
  });
  const selectedPet = pets.data?.find((pet) => String(pet.id) === animalId);
  const phone = payload?.client_phone ?? tutor?.phone;
  const breed = payload?.animal_breed ?? selectedPet?.breed;

  return (
    <Form {...form}>
      <form
        aria-label="Agendamento"
        className={panelClass}
        onSubmit={form.handleSubmit((values) => onSubmit(toAppointmentWrite(values)))}
      >
        <FormField
          control={form.control}
          name="visit_type_id"
          render={({ field }) => (
            <FormItem>
              <FormLabel className={fieldLabelClass}>Tipo de visita</FormLabel>
              <FormControl>
                <select
                  className={selectClass}
                  value={field.value}
                  onChange={(event) => {
                    field.onChange(event.target.value);
                    setVisitTypeId(event.target.value);
                    form.setValue("visit_type_status_id", "");
                  }}
                >
                  <option value="">Selecione</option>
                  {visitTypes.data?.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.name}
                    </option>
                  ))}
                </select>
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="visit_type_status_id"
          render={({ field }) => (
            <FormItem>
              <FormLabel className={fieldLabelClass}>Status</FormLabel>
              <FormControl>
                <select className={selectClass} value={field.value} onChange={field.onChange}>
                  <option value="">Selecione</option>
                  {statusOptions.map((option) =>
                    option.id === undefined ? null : (
                      <option key={option.id} value={option.id}>
                        {option.label}
                      </option>
                    ),
                  )}
                </select>
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <InputField control={form.control} name="duration_minutes" label="Duração (minutos)" />
        <InputField control={form.control} name="appointment_date" label="Data" type="date" />
        <FormField
          control={form.control}
          name="professional_id"
          render={({ field }) => (
            <FormItem>
              <FormLabel className={fieldLabelClass}>Profissional</FormLabel>
              <FormControl>
                {staff.isSuccess &&
                (field.value === "" ||
                  displayedProfessionalValue(field.value, professionals) !== "") ? (
                  <select className={selectClass} value={field.value} onChange={field.onChange}>
                    <option value="">Selecione</option>
                    {professionals.map((person) => (
                      <option key={person.id} value={String(person.id)}>
                        {person.name}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    className={selectClass}
                    inputMode="numeric"
                    value={field.value}
                    onChange={field.onChange}
                  />
                )}
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <InputField control={form.control} name="start_time" label="Início" type="time" />
        <FormField
          control={form.control}
          name="client_name"
          render={({ field }) => (
            <FormItem>
              <FormLabel className={fieldLabelClass}>Cliente</FormLabel>
              <FormControl>
                <input
                  className={selectClass}
                  value={field.value}
                  onChange={(event) => {
                    field.onChange(event.target.value);
                    setClientName(event.target.value);
                  }}
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <InputField control={form.control} name="chart_number" label="Número da ficha" />
        <FormField
          control={form.control}
          name="animal_id"
          render={({ field }) => (
            <FormItem>
              <FormLabel className={fieldLabelClass}>Animal</FormLabel>
              <FormControl>
                {pets.isSuccess ? (
                  <select
                    className={selectClass}
                    value={field.value}
                    onChange={(event) => {
                      field.onChange(event.target.value);
                      setAnimalId(event.target.value);
                    }}
                  >
                    <option value="">Selecione</option>
                    {pets.data.map((pet) => (
                      <option key={pet.id} value={pet.id}>
                        {pet.name}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    className={selectClass}
                    inputMode="numeric"
                    value={field.value}
                    onChange={(event) => {
                      field.onChange(event.target.value);
                      setAnimalId(event.target.value);
                    }}
                  />
                )}
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="schedule_set"
          render={({ field }) => (
            <FormItem>
              <FormLabel className={fieldLabelClass}>Conjunto</FormLabel>
              <FormControl>
                <select className={selectClass} value={field.value} onChange={field.onChange}>
                  <option value="upcoming">upcoming</option>
                  <option value="done">done</option>
                </select>
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="recurring"
          render={({ field }) => (
            <FormItem>
              <label className="flex items-center gap-2 text-sm">
                <input
                  type="checkbox"
                  className="accent-primary"
                  checked={field.value}
                  onChange={(event) => field.onChange(event.target.checked)}
                />
                Recorrente
              </label>
              <FormMessage />
            </FormItem>
          )}
        />
        <p>Telefone: {phone ?? "—"}</p>
        <p>Raça: {breed ?? "—"}</p>
        {payload && <p>Pacotes ativos: {packagesText(payload.active_packages)}</p>}
        {error && (
          <div className="flex flex-col gap-3">
            <p>{error}</p>
            <Button type="button" variant="outline" onClick={onRetry}>
              Tentar de novo
            </Button>
          </div>
        )}
        <Button type="submit" disabled={pending}>
          Salvar
        </Button>
      </form>
    </Form>
  );
}
