<template>
  <div class="space-y-6 dash-root">

    <!-- ════════════════════════════════════════════════════════════
         HERO STRIP — already dark, just needs minor dark-tune
    ════════════════════════════════════════════════════════════ -->
    <section class="dash-hero relative overflow-hidden rounded-2xl">
      <div class="absolute inset-0 bg-gradient-to-br from-slate-900 via-blue-900 to-indigo-900 dark:from-slate-950 dark:via-blue-950 dark:to-indigo-950"></div>
      <div class="absolute -top-24 -right-24 w-72 h-72 bg-blue-500/20 rounded-full blur-3xl"></div>
      <div class="absolute -bottom-32 -left-16 w-80 h-80 bg-indigo-500/20 rounded-full blur-3xl"></div>

      <!-- Thin gradient accent line on top -->
      <div class="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-blue-500/60 dark:via-blue-400/60 to-transparent"></div>

      <div class="relative flex flex-col md:flex-row md:items-center justify-between gap-5 p-6 md:p-7">
        <div class="text-white">
          <div class="flex items-center gap-4">
            <!-- Professional initials avatar -->
            <div class="relative shrink-0">
              <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-blue-400 to-indigo-600 flex items-center justify-center text-white font-bold text-base tracking-wide shadow-lg shadow-blue-900/40 ring-1 ring-white/20">
                {{ (authStore.displayName || 'A').split(' ').map(w => w[0]).join('').slice(0,2).toUpperCase() }}
              </div>
              <span class="absolute -bottom-0.5 -right-0.5 w-3.5 h-3.5 rounded-full bg-emerald-400 border-2 border-slate-900 shadow"></span>
            </div>
            <div>
              <h1 class="text-[22px] md:text-2xl font-bold tracking-tight leading-tight text-white">
                {{ greeting }}, {{ authStore.displayName }}
              </h1>
              <p class="text-[12.5px] text-blue-100/85 mt-1 tabular-nums font-medium">
                {{ currentDate }} <span class="text-blue-300/60 mx-1">·</span> {{ currentTime }}
                <span class="text-blue-300/60 mx-1">·</span>
                <span class="text-blue-200">Here's your hospital overview</span>
              </p>
            </div>
          </div>
        </div>

        <div class="flex items-center gap-3">
          <!-- Compact status pill -->
          <div class="hidden md:flex items-center gap-2.5 px-3.5 py-2 rounded-xl bg-white/[0.08] border border-white/15 backdrop-blur">
            <span class="relative flex w-2 h-2">
              <span class="absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75 animate-ping"></span>
              <span class="relative inline-flex rounded-full h-2 w-2 bg-emerald-400"></span>
            </span>
            <div class="flex flex-col leading-tight">
              <span class="text-[9px] text-blue-200/80 uppercase tracking-[0.15em] font-bold">System</span>
              <span class="text-[11.5px] font-bold text-emerald-300">Operational</span>
            </div>
          </div>

          <!-- Refresh button — glassmorphic, professional -->
          <button @click="refresh" :disabled="loading"
            class="group px-4 py-2.5 text-xs font-semibold text-white bg-white/[0.10] hover:bg-white/[0.18] border border-white/20 hover:border-white/30 rounded-xl transition-all flex items-center gap-2 disabled:opacity-60 backdrop-blur shadow-lg shadow-blue-950/30">
            <svg :class="['w-4 h-4 transition-transform group-hover:rotate-180', loading && 'animate-spin']"
                 fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2.5">
              <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            {{ loading ? 'Refreshing…' : 'Refresh' }}
          </button>
        </div>
      </div>
    </section>

    <template v-if="metrics">

      <!-- ════════════════════════════════════════════════════════════
           REVENUE TRIO
      ════════════════════════════════════════════════════════════ -->
      <section class="grid grid-cols-1 md:grid-cols-3 gap-4 dash-stagger">

        <!-- Total Revenue — professional KPI (theme-aware) -->
        <div class="dash-card group relative overflow-hidden rounded-2xl p-5 bg-white dark:bg-gradient-to-br dark:from-slate-800 dark:via-slate-900 dark:to-slate-950 border border-slate-200 dark:border-slate-700/60 shadow-sm hover:shadow-xl shadow-slate-200/60 dark:shadow-slate-900/30 hover:border-emerald-300 dark:hover:border-emerald-500/40 transition-all">
          <!-- Left accent bar (emerald = revenue) -->
          <div class="absolute top-0 left-0 bottom-0 w-1 bg-gradient-to-b from-emerald-400 via-emerald-500 to-cyan-500"></div>
          <!-- Soft ambient glow -->
          <div class="absolute -top-10 -right-10 w-40 h-40 bg-emerald-500/5 dark:bg-emerald-500/10 rounded-full blur-3xl group-hover:bg-emerald-500/10 dark:group-hover:bg-emerald-500/15 transition-colors"></div>

          <div class="relative pl-2">
            <div class="flex items-center justify-between mb-4">
              <p class="text-[10px] text-slate-500 dark:text-slate-400 uppercase tracking-[0.18em] font-bold">Total Revenue</p>
              <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-100 to-emerald-200 dark:from-emerald-400/20 dark:to-emerald-600/20 border border-emerald-200 dark:border-emerald-400/30 flex items-center justify-center group-hover:scale-110 transition-transform">
                <CurrencyRupeeIcon class="w-5 h-5 text-emerald-600 dark:text-emerald-300" />
              </div>
            </div>
            <p class="text-[32px] font-bold tracking-tight tabular-nums leading-none text-slate-900 dark:text-white">
              ₹{{ formatNum(metrics.revenue.total_revenue) }}
            </p>
            <div class="flex items-center gap-2 mt-3">
              <span class="text-[11px] text-slate-500 dark:text-slate-400 font-medium">All-time earnings</span>
              <span class="inline-flex items-center gap-1.5 text-[10px] px-2 py-0.5 bg-emerald-100 dark:bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 rounded-full font-bold border border-emerald-200 dark:border-emerald-500/30">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 dark:bg-emerald-400 animate-pulse"></span>
                Active
              </span>
            </div>
          </div>
        </div>

        <!-- Collected -->
        <div class="dash-card group relative overflow-hidden rounded-2xl p-5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-emerald-300 dark:hover:border-emerald-700 hover:shadow-xl hover:shadow-emerald-100/60 dark:hover:shadow-emerald-900/30 transition-all">
          <div class="absolute top-0 right-0 w-28 h-28 bg-emerald-50 dark:bg-emerald-950/40 rounded-full -mr-14 -mt-14"></div>
          <div class="relative">
            <div class="flex items-center justify-between mb-4">
              <p class="text-[10px] text-emerald-700 dark:text-emerald-400 uppercase tracking-[0.18em] font-bold">Collected</p>
              <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-400 to-emerald-600 text-white flex items-center justify-center shadow-md shadow-emerald-200 dark:shadow-emerald-900/40 group-hover:scale-110 transition-transform">
                <CheckBadgeIcon class="w-5 h-5" />
              </div>
            </div>
            <p class="text-[32px] font-bold text-emerald-700 dark:text-emerald-400 tracking-tight tabular-nums leading-none">
              ₹{{ formatNum(metrics.revenue.collected_revenue) }}
            </p>
            <div class="mt-4">
              <div class="flex justify-between text-[10px] mb-1.5">
                <span class="font-semibold text-slate-600 dark:text-slate-400 uppercase tracking-wider">Collection Rate</span>
                <span class="font-bold text-emerald-700 dark:text-emerald-400 tabular-nums">{{ collectionRate }}%</span>
              </div>
              <div class="h-2 bg-emerald-100 dark:bg-emerald-950/40 rounded-full overflow-hidden">
                <div class="h-full bg-gradient-to-r from-emerald-400 via-emerald-500 to-green-500 transition-all duration-1000 ease-out rounded-full"
                  :style="{ width: collectionRate + '%' }"></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Pending -->
        <div class="dash-card group relative overflow-hidden rounded-2xl p-5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-amber-300 dark:hover:border-amber-700 hover:shadow-xl hover:shadow-amber-100/60 dark:hover:shadow-amber-900/30 transition-all">
          <div class="absolute top-0 right-0 w-28 h-28 bg-amber-50 dark:bg-amber-950/40 rounded-full -mr-14 -mt-14"></div>
          <div class="relative">
            <div class="flex items-center justify-between mb-4">
              <p class="text-[10px] text-amber-700 dark:text-amber-400 uppercase tracking-[0.18em] font-bold">Pending</p>
              <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-400 to-orange-500 text-white flex items-center justify-center shadow-md shadow-amber-200 dark:shadow-amber-900/40 group-hover:scale-110 transition-transform">
                <ClockIcon class="w-5 h-5" />
              </div>
            </div>
            <p class="text-[32px] font-bold text-amber-700 dark:text-amber-400 tracking-tight tabular-nums leading-none">
              ₹{{ formatNum(metrics.revenue.pending_revenue) }}
            </p>
            <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-3">Outstanding balance to collect</p>
          </div>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════
           KPI QUICK STATS (4 cards)
      ════════════════════════════════════════════════════════════ -->
      <section class="grid grid-cols-2 md:grid-cols-4 gap-3 dash-stagger">
        <button v-for="stat in stats" :key="stat.label"
          @click="$router.push(stat.route)"
          :class="['dash-kpi group relative overflow-hidden rounded-xl p-4 text-left transition-all',
                   'bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:-translate-y-0.5 hover:shadow-lg',
                   stat.hoverBorder, stat.hoverBorderDark]">
          <div :class="['absolute top-0 right-0 w-20 h-20 rounded-full -mr-10 -mt-10 opacity-60 group-hover:opacity-100 transition-opacity', stat.bgSoft, stat.bgSoftDark]"></div>
          <div class="relative">
            <div class="flex items-center justify-between mb-2.5">
              <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-[0.15em]">{{ stat.label }}</p>
              <div :class="['w-9 h-9 rounded-lg flex items-center justify-center shadow-sm group-hover:scale-110 group-hover:rotate-3 transition-transform', stat.iconBg]">
                <component :is="stat.icon" class="w-5 h-5 text-white" />
              </div>
            </div>
            <p class="text-[28px] font-bold text-slate-900 dark:text-slate-100 tracking-tight tabular-nums leading-none">
              {{ stat.value }}
            </p>
            <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1.5">{{ stat.desc }}</p>
          </div>
        </button>
      </section>

      <!-- ════════════════════════════════════════════════════════════
           CHARTS ROW
      ════════════════════════════════════════════════════════════ -->
      <section class="grid grid-cols-1 lg:grid-cols-3 gap-4 dash-stagger">

        <!-- Revenue Chart -->
        <div class="lg:col-span-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-2xl overflow-hidden hover:shadow-lg transition-shadow">
          <div class="px-5 py-4 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center bg-gradient-to-r from-slate-50/80 to-white dark:from-slate-900 dark:to-slate-900">
            <div>
              <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
                <span class="inline-block w-1 h-4 bg-gradient-to-b from-blue-500 to-indigo-600 rounded"></span>
                Revenue Analytics
              </h3>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">Monthly revenue trends</p>
            </div>
            <div class="flex items-center gap-3 text-[11px]">
              <span class="flex items-center gap-1.5 px-2.5 py-1 bg-blue-50 dark:bg-blue-950/40 rounded-full">
                <span class="w-2 h-2 bg-blue-500 rounded-full"></span>
                <span class="text-blue-700 dark:text-blue-300 font-semibold">Revenue</span>
              </span>
              <span class="flex items-center gap-1.5 px-2.5 py-1 bg-emerald-50 dark:bg-emerald-950/40 rounded-full">
                <span class="w-2 h-2 bg-emerald-500 rounded-full"></span>
                <span class="text-emerald-700 dark:text-emerald-300 font-semibold">Collected</span>
              </span>
            </div>
          </div>
          <div class="p-5">
            <RevenueChart :data="metrics.monthly_revenue" />
          </div>
        </div>

        <!-- Appointment Status -->
        <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-2xl overflow-hidden hover:shadow-lg transition-shadow">
          <div class="px-5 py-4 border-b border-slate-100 dark:border-slate-800 bg-gradient-to-r from-slate-50/80 to-white dark:from-slate-900 dark:to-slate-900">
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
              <span class="inline-block w-1 h-4 bg-gradient-to-b from-purple-500 to-pink-500 rounded"></span>
              Appointment Status
            </h3>
            <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">Distribution overview</p>
          </div>
          <div class="p-5">
            <AppointmentChart :data="metrics.appointment_stats" />
          </div>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════
           TODAY'S ACTIVITY (4 quick links)
      ════════════════════════════════════════════════════════════ -->
      <section class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-2xl p-5 dash-stagger hover:shadow-lg transition-shadow">
        <div class="flex justify-between items-center mb-4">
          <div>
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
              <span class="inline-block w-1 h-4 bg-gradient-to-b from-emerald-500 to-teal-500 rounded"></span>
              Today's Activity
            </h3>
            <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">{{ currentDate }}</p>
          </div>
          <span class="flex items-center gap-1.5 text-[11px] font-bold text-emerald-700 dark:text-emerald-300 px-2.5 py-1 bg-emerald-50 dark:bg-emerald-950/40 rounded-full border border-emerald-200 dark:border-emerald-800">
            <span class="relative flex w-1.5 h-1.5">
              <span class="absolute inline-flex h-full w-full rounded-full bg-emerald-500 opacity-75 animate-ping"></span>
              <span class="relative inline-flex rounded-full h-1.5 w-1.5 bg-emerald-500"></span>
            </span>
            LIVE
          </span>
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
          <button @click="$router.push('/appointments')"
            class="dash-activity group relative overflow-hidden flex items-center gap-3 p-4 rounded-xl border border-blue-100 dark:border-blue-900/50 bg-gradient-to-br from-blue-50 to-blue-100/60 dark:from-blue-950/40 dark:to-blue-900/20 hover:from-blue-100 hover:to-blue-200/80 dark:hover:from-blue-900/50 dark:hover:to-blue-800/40 hover:border-blue-300 dark:hover:border-blue-700 hover:shadow-md transition-all text-left">
            <div class="w-11 h-11 bg-gradient-to-br from-blue-500 to-blue-700 rounded-xl flex items-center justify-center text-white shadow-md shadow-blue-200 dark:shadow-blue-900/40 group-hover:scale-110 group-hover:rotate-3 transition-transform"><CalendarDaysIcon class="w-5 h-5" /></div>
            <div class="flex-1">
              <p class="text-2xl font-bold text-blue-700 dark:text-blue-300 leading-tight tabular-nums">{{ metrics.today.appointments }}</p>
              <p class="text-[11px] text-blue-700/80 dark:text-blue-300/80 font-semibold mt-0.5 flex items-center gap-1">
                Appointments <span class="opacity-0 group-hover:opacity-100 group-hover:translate-x-1 transition-all">→</span>
              </p>
            </div>
          </button>

          <button @click="$router.push('/encounters')"
            class="dash-activity group relative overflow-hidden flex items-center gap-3 p-4 rounded-xl border border-emerald-100 dark:border-emerald-900/50 bg-gradient-to-br from-emerald-50 to-emerald-100/60 dark:from-emerald-950/40 dark:to-emerald-900/20 hover:from-emerald-100 hover:to-emerald-200/80 dark:hover:from-emerald-900/50 dark:hover:to-emerald-800/40 hover:border-emerald-300 dark:hover:border-emerald-700 hover:shadow-md transition-all text-left">
            <div class="w-11 h-11 bg-gradient-to-br from-emerald-500 to-emerald-700 rounded-xl flex items-center justify-center text-white shadow-md shadow-emerald-200 dark:shadow-emerald-900/40 group-hover:scale-110 group-hover:rotate-3 transition-transform"><ClipboardDocumentListIcon class="w-5 h-5" /></div>
            <div class="flex-1">
              <p class="text-2xl font-bold text-emerald-700 dark:text-emerald-300 leading-tight tabular-nums">{{ metrics.today.encounters }}</p>
              <p class="text-[11px] text-emerald-700/80 dark:text-emerald-300/80 font-semibold mt-0.5 flex items-center gap-1">
                Encounters <span class="opacity-0 group-hover:opacity-100 group-hover:translate-x-1 transition-all">→</span>
              </p>
            </div>
          </button>

          <button @click="$router.push('/prescriptions')"
            class="dash-activity group relative overflow-hidden flex items-center gap-3 p-4 rounded-xl border border-purple-100 dark:border-purple-900/50 bg-gradient-to-br from-purple-50 to-purple-100/60 dark:from-purple-950/40 dark:to-purple-900/20 hover:from-purple-100 hover:to-purple-200/80 dark:hover:from-purple-900/50 dark:hover:to-purple-800/40 hover:border-purple-300 dark:hover:border-purple-700 hover:shadow-md transition-all text-left">
            <div class="w-11 h-11 bg-gradient-to-br from-purple-500 to-purple-700 rounded-xl flex items-center justify-center text-white shadow-md shadow-purple-200 dark:shadow-purple-900/40 group-hover:scale-110 group-hover:rotate-3 transition-transform"><DocumentTextIcon class="w-5 h-5" /></div>
            <div class="flex-1">
              <p class="text-2xl font-bold text-purple-700 dark:text-purple-300 leading-tight tabular-nums">{{ pendingPrescriptions }}</p>
              <p class="text-[11px] text-purple-700/80 dark:text-purple-300/80 font-semibold mt-0.5 flex items-center gap-1">
                Pending Rx <span class="opacity-0 group-hover:opacity-100 group-hover:translate-x-1 transition-all">→</span>
              </p>
            </div>
          </button>

          <button @click="$router.push('/lab-tests')"
            class="dash-activity group relative overflow-hidden flex items-center gap-3 p-4 rounded-xl border border-orange-100 dark:border-orange-900/50 bg-gradient-to-br from-orange-50 to-orange-100/60 dark:from-orange-950/40 dark:to-orange-900/20 hover:from-orange-100 hover:to-orange-200/80 dark:hover:from-orange-900/50 dark:hover:to-orange-800/40 hover:border-orange-300 dark:hover:border-orange-700 hover:shadow-md transition-all text-left">
            <div class="w-11 h-11 bg-gradient-to-br from-orange-500 to-orange-700 rounded-xl flex items-center justify-center text-white shadow-md shadow-orange-200 dark:shadow-orange-900/40 group-hover:scale-110 group-hover:rotate-3 transition-transform"><BeakerIcon class="w-5 h-5" /></div>
            <div class="flex-1">
              <p class="text-2xl font-bold text-orange-700 dark:text-orange-300 leading-tight tabular-nums">{{ pendingLabTests }}</p>
              <p class="text-[11px] text-orange-700/80 dark:text-orange-300/80 font-semibold mt-0.5 flex items-center gap-1">
                Pending Labs <span class="opacity-0 group-hover:opacity-100 group-hover:translate-x-1 transition-all">→</span>
              </p>
            </div>
          </button>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════
           DEPARTMENTS OVERVIEW
      ════════════════════════════════════════════════════════════ -->
      <section class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-2xl overflow-hidden dash-stagger hover:shadow-lg transition-shadow">
        <div class="px-5 py-4 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center bg-gradient-to-r from-slate-50/80 to-white dark:from-slate-900 dark:to-slate-900">
          <div>
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
              <span class="inline-block w-1 h-4 bg-gradient-to-b from-cyan-500 to-blue-500 rounded"></span>
              Departments Overview
            </h3>
            <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">{{ departmentStore.list.length }} active departments</p>
          </div>
          <router-link to="/departments"
            class="text-[11px] text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 font-bold flex items-center gap-1 px-3 py-1.5 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-950/40 transition-colors">
            View All <span>→</span>
          </router-link>
        </div>

        <div class="p-5">
          <div v-if="departmentStore.list.length === 0" class="text-center py-10 text-xs text-slate-400 dark:text-slate-500">
            <BuildingOffice2Icon class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
            No departments yet
          </div>
          <div v-else class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
            <router-link
              v-for="dept in departmentStore.list.slice(0, 8)"
              :key="dept.name"
              :to="`/departments/${dept.name}`"
              class="dash-dept group relative overflow-hidden block p-4 rounded-xl border border-slate-200 dark:border-slate-700 hover:border-slate-300 dark:hover:border-slate-600 hover:shadow-md hover:-translate-y-0.5 transition-all bg-gradient-to-br from-white to-slate-50/50 dark:from-slate-800/60 dark:to-slate-900"
            >
              <div class="flex items-center justify-between mb-3">
                <div :class="['w-11 h-11 rounded-xl flex items-center justify-center shadow-sm group-hover:scale-110 group-hover:rotate-3 transition-transform', getDeptColor(dept.department_name)]">
                  <component :is="getDeptIcon(dept.department_name)" class="w-5 h-5 text-slate-700 dark:text-slate-200" :stroke-width="2" />
                </div>
                <span class="text-slate-300 dark:text-slate-600 group-hover:text-blue-600 dark:group-hover:text-blue-400 group-hover:translate-x-1 transition-all">→</span>
              </div>
              <h4 class="font-bold text-sm text-slate-800 dark:text-slate-100 truncate">{{ dept.department_name }}</h4>
              <div class="flex justify-between mt-3 pt-3 border-t border-slate-100 dark:border-slate-800 text-[11px]">
                <span class="text-slate-500 dark:text-slate-400 flex items-center gap-1">
                  <span>👨‍⚕️</span>
                  <strong class="text-slate-700 dark:text-slate-200 tabular-nums">{{ dept.doctor_count || 0 }}</strong>
                </span>
                <span class="text-blue-600 dark:text-blue-400 font-bold flex items-center gap-1 tabular-nums">
                  <span>📅</span> {{ dept.appointment_count || 0 }}
                </span>
              </div>
            </router-link>
          </div>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════
           BOTTOM ROW — Top Doctors + Inventory Alerts
      ════════════════════════════════════════════════════════════ -->
      <section class="grid grid-cols-1 lg:grid-cols-2 gap-4 dash-stagger">

        <!-- Top Doctors -->
        <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-2xl overflow-hidden hover:shadow-lg transition-shadow">
          <div class="px-5 py-4 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center bg-gradient-to-r from-amber-50/40 to-white dark:from-amber-950/20 dark:to-slate-900">
            <div>
              <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
                <TrophyIcon class="w-4 h-4 text-amber-500" /> Top Performing Doctors
              </h3>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">Most appointments this period</p>
            </div>
            <router-link to="/doctors" class="text-[11px] text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 font-bold px-3 py-1.5 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-950/40 transition-colors">
              View All →
            </router-link>
          </div>

          <div class="p-3">
            <div v-if="!metrics.top_doctors?.length" class="text-center py-10 text-xs text-slate-400 dark:text-slate-500">
              <IdentificationIcon class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
              No data yet
            </div>
            <div v-else class="space-y-1">
              <div v-for="(doc, idx) in metrics.top_doctors" :key="doc.doctor"
                class="flex items-center gap-3 p-3 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors group cursor-pointer">
                <div :class="['w-9 h-9 rounded-xl flex items-center justify-center text-xs font-bold flex-shrink-0 shadow-sm', getRankStyle(idx)]">
                  {{ idx + 1 }}
                </div>

                <div class="flex-1 min-w-0">
                  <p class="font-bold text-sm text-slate-800 dark:text-slate-100 truncate group-hover:text-blue-700 dark:group-hover:text-blue-300 transition-colors">{{ doc.doctor_name }}</p>
                  <p class="text-[11px] text-slate-500 dark:text-slate-400 truncate">{{ doc.specialization }}</p>
                </div>

                <div class="text-right">
                  <p class="text-lg font-bold text-blue-600 dark:text-blue-400 tabular-nums leading-none">{{ doc.appointment_count }}</p>
                  <p class="text-[9px] text-slate-500 dark:text-slate-400 font-bold uppercase tracking-wider mt-1">appts</p>
                </div>

                <div class="w-16">
                  <div class="h-2 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                    <div class="h-full bg-gradient-to-r from-blue-400 via-blue-500 to-indigo-600 transition-all duration-1000 rounded-full"
                      :style="{ width: getDocPercent(doc, idx) + '%' }"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Inventory Alerts -->
        <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-2xl overflow-hidden hover:shadow-lg transition-shadow">
          <div class="px-5 py-4 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center bg-gradient-to-r from-amber-50/40 to-white dark:from-amber-950/20 dark:to-slate-900">
            <div>
              <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
                <ExclamationTriangleIcon class="w-4 h-4 text-amber-500" /> Inventory Alerts
              </h3>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">Medicines requiring attention</p>
            </div>
            <router-link to="/medicines" class="text-[11px] text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 font-bold px-3 py-1.5 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-950/40 transition-colors">
              Manage →
            </router-link>
          </div>

          <div class="p-3">
            <div v-if="!metrics.low_stock_alerts?.length" class="text-center py-10">
              <div class="w-14 h-14 bg-gradient-to-br from-emerald-100 to-emerald-200 dark:from-emerald-900/60 dark:to-emerald-800/40 rounded-2xl mx-auto flex items-center justify-center mb-3 shadow-md shadow-emerald-100 dark:shadow-emerald-900/30">
                <CheckCircleSolid class="w-7 h-7 text-emerald-600 dark:text-emerald-400" />
              </div>
              <p class="text-sm font-bold text-emerald-700 dark:text-emerald-300">All Well Stocked</p>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">No medicines need restocking</p>
            </div>
            <div v-else class="space-y-1">
              <router-link to="/medicines" v-for="med in metrics.low_stock_alerts.slice(0, 5)" :key="med.medicine_name"
                class="flex items-center gap-3 p-3 rounded-xl hover:bg-amber-50/70 dark:hover:bg-amber-950/30 transition-colors group">
                <div :class="['w-9 h-9 rounded-xl flex items-center justify-center text-base flex-shrink-0 shadow-sm',
                  med.stock_quantity === 0
                    ? 'bg-gradient-to-br from-red-100 to-red-200 dark:from-red-900/60 dark:to-red-800/40 text-red-700 dark:text-red-300'
                    : 'bg-gradient-to-br from-amber-100 to-amber-200 dark:from-amber-900/60 dark:to-amber-800/40 text-amber-700 dark:text-amber-300']">
                  <ExclamationTriangleIcon :class="['w-5 h-5', med.stock_quantity === 0 ? 'text-red-600 dark:text-red-400' : 'text-amber-600 dark:text-amber-400']" />
                </div>

                <div class="flex-1 min-w-0">
                  <p class="font-bold text-sm text-slate-800 dark:text-slate-100 truncate group-hover:text-amber-700 dark:group-hover:text-amber-300 transition-colors">{{ med.medicine_name }}</p>
                  <p class="text-[11px] text-slate-500 dark:text-slate-400">
                    Reorder level: <strong class="text-slate-700 dark:text-slate-200 tabular-nums">{{ med.reorder_level }}</strong>
                  </p>
                </div>

                <div class="text-right">
                  <p :class="['text-lg font-bold tabular-nums leading-none',
                    med.stock_quantity === 0
                      ? 'text-red-600 dark:text-red-400'
                      : 'text-amber-600 dark:text-amber-400']">
                    {{ med.stock_quantity }}
                  </p>
                  <p class="text-[9px] text-slate-500 dark:text-slate-400 font-bold uppercase tracking-wider mt-1">in stock</p>
                </div>
              </router-link>
            </div>
          </div>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════
           QUICK ACTIONS FOOTER
      ════════════════════════════════════════════════════════════ -->
      <section class="relative overflow-hidden rounded-2xl dash-stagger">
        <div class="absolute inset-0 bg-gradient-to-r from-slate-900 via-blue-900 to-indigo-900 dark:from-slate-950 dark:via-blue-950 dark:to-indigo-950"></div>
        <div class="absolute -top-16 -right-16 w-56 h-56 bg-blue-500/15 rounded-full blur-3xl"></div>
        <div class="absolute -bottom-16 -left-16 w-56 h-56 bg-indigo-500/15 rounded-full blur-3xl"></div>

        <div class="relative flex flex-col md:flex-row md:items-center justify-between gap-4 p-5 text-white">
          <div>
            <h3 class="font-bold text-sm flex items-center gap-2">
              <BoltIcon class="w-4 h-4" /> Quick Actions
            </h3>
            <p class="text-[11px] text-blue-200/80 mt-0.5">Jump to common tasks</p>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <router-link to="/consultation"
              class="group px-4 py-2.5 text-xs font-bold bg-white/10 hover:bg-white/20 backdrop-blur border border-white/20 rounded-xl transition-all flex items-center gap-2">
              <ChatBubbleLeftEllipsisIcon class="w-4 h-4 group-hover:scale-110 transition-transform" />
              Start Consultation
            </router-link>
            <router-link to="/patients"
              class="group px-4 py-2.5 text-xs font-bold bg-white/10 hover:bg-white/20 backdrop-blur border border-white/20 rounded-xl transition-all flex items-center gap-2">
              <UserPlusIcon class="w-4 h-4 group-hover:scale-110 transition-transform" />
              New Patient
            </router-link>
            <router-link to="/billing"
              class="group px-4 py-2.5 text-xs font-bold bg-gradient-to-r from-emerald-500 to-green-500 hover:from-emerald-400 hover:to-green-400 rounded-xl shadow-lg shadow-emerald-900/40 transition-all flex items-center gap-2">
              <CurrencyRupeeIcon class="w-4 h-4 group-hover:scale-110 transition-transform" />
              Generate Bill
            </router-link>
          </div>
        </div>
      </section>
    </template>

    <!-- Loading Skeleton -->
    <div v-else class="space-y-4">
      <div v-for="i in 5" :key="i" class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-2xl p-5">
        <div class="h-4 bg-slate-100 dark:bg-slate-800 rounded animate-pulse w-1/3 mb-3"></div>
        <div class="h-8 bg-slate-100 dark:bg-slate-800 rounded animate-pulse w-1/2"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useDashboardStore, useDepartmentStore, usePrescriptionStore, useLabTestStore } from '@/stores'
import RevenueChart from '@/components/charts/RevenueChart.vue'
import AppointmentChart from '@/components/charts/AppointmentChart.vue'
import dayjs from 'dayjs'

// ─── Heroicons (Phase 1 emoji → icon migration) ───
import {
  BanknotesIcon, CheckBadgeIcon, ClockIcon,
  UserGroupIcon, IdentificationIcon, CalendarDaysIcon, ClipboardDocumentListIcon,
  CalendarIcon, ChatBubbleLeftEllipsisIcon, DocumentTextIcon, BeakerIcon,
  TrophyIcon, ExclamationTriangleIcon, BoltIcon, ArrowPathIcon,
  HandRaisedIcon, CheckCircleIcon, SignalIcon, ArrowRightIcon,
  CurrencyRupeeIcon, UserPlusIcon, ArchiveBoxXMarkIcon,
} from '@heroicons/vue/24/outline'

import {
  CheckCircleIcon as CheckCircleSolid,
} from '@heroicons/vue/24/solid'

// ─── Lucide medical icons (department specialties) ───
import {
  HeartPulse,      // Cardiology
  Baby,            // Pediatrics
  Bone,            // Orthopedics
  PersonStanding,  // Gynecology
  Stethoscope,     // General Medicine / Allopathy fallback
  Hand,            // Dermatology
  Brain,           // Neurology
  Ear,             // ENT
  ScanLine,        // Radiology
  Ribbon,          // Oncology
  BrainCog,        // Psychiatry
  Droplet,         // Urology
  Cross,           // Allopathy
  Building2,       // Generic department fallback
} from 'lucide-vue-next'

const authStore = useAuthStore()
const dashboardStore = useDashboardStore()
const departmentStore = useDepartmentStore()
const prescriptionStore = usePrescriptionStore()
const labTestStore = useLabTestStore()

const pendingPrescriptions = computed(() => {
  return prescriptionStore.list.filter(p => p.status === "Active").length
})

const pendingLabTests = computed(() => {
  return labTestStore.list.filter(t => t.status === "Pending").length
})

const loading = ref(false)
const currentTime = ref(dayjs().format('HH:mm'))

const metrics = computed(() => dashboardStore.metrics)
const currentDate = computed(() => dayjs().format('dddd, MMMM D, YYYY'))

// Time-aware greeting: morning / afternoon / evening
const greeting = computed(() => {
  const h = dayjs().hour()
  if (h < 12) return 'Good morning'
  if (h < 17) return 'Good afternoon'
  return 'Good evening'
})

const collectionRate = computed(() => {
  if (!metrics.value?.revenue?.total_revenue) return 0
  return Math.round((metrics.value.revenue.collected_revenue / metrics.value.revenue.total_revenue) * 100)
})

// Maps a department name to a Lucide component (specialty-appropriate).
const deptIcons = {
  'Cardiology':       HeartPulse,
  'Pediatrics':       Baby,
  'Orthopedics':      Bone,
  'Gynecology':       PersonStanding,
  'General Medicine': Stethoscope,
  'Dermatology':      Hand,
  'Neurology':        Brain,
  'ENT':              Ear,
  'Radiology':        ScanLine,
  'Oncology':         Ribbon,
  'Psychiatry':       BrainCog,
  'Urology':          Droplet,
  'Allopathy':        Cross,
}

// Light + dark gradient tile backgrounds, per specialty
const deptColors = {
  'Cardiology': 'bg-gradient-to-br from-red-50 to-rose-100 dark:from-red-950/50 dark:to-rose-900/30',
  'Pediatrics': 'bg-gradient-to-br from-pink-50 to-pink-100 dark:from-pink-950/50 dark:to-pink-900/30',
  'Orthopedics': 'bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-950/50 dark:to-blue-900/30',
  'Gynecology': 'bg-gradient-to-br from-purple-50 to-purple-100 dark:from-purple-950/50 dark:to-purple-900/30',
  'General Medicine': 'bg-gradient-to-br from-emerald-50 to-emerald-100 dark:from-emerald-950/50 dark:to-emerald-900/30',
  'Dermatology': 'bg-gradient-to-br from-amber-50 to-amber-100 dark:from-amber-950/50 dark:to-amber-900/30',
  'Neurology': 'bg-gradient-to-br from-indigo-50 to-indigo-100 dark:from-indigo-950/50 dark:to-indigo-900/30',
  'ENT': 'bg-gradient-to-br from-yellow-50 to-yellow-100 dark:from-yellow-950/50 dark:to-yellow-900/30',
  'Radiology': 'bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-800/60 dark:to-slate-700/40',
  'Oncology': 'bg-gradient-to-br from-violet-50 to-violet-100 dark:from-violet-950/50 dark:to-violet-900/30',
  'Psychiatry': 'bg-gradient-to-br from-teal-50 to-teal-100 dark:from-teal-950/50 dark:to-teal-900/30',
  'Urology': 'bg-gradient-to-br from-cyan-50 to-cyan-100 dark:from-cyan-950/50 dark:to-cyan-900/30',
  'Allopathy': 'bg-gradient-to-br from-blue-50 to-cyan-100 dark:from-blue-950/50 dark:to-cyan-900/30',
}

const getDeptIcon = (name) => deptIcons[name] || Building2
const getDeptColor = (name) => deptColors[name] || 'bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-800/60 dark:to-slate-700/40'

const stats = computed(() => {
  if (!metrics.value) return []
  const o = metrics.value.overview
  return [
    {
      label: 'Patients', value: o.total_patients, icon: UserGroupIcon,
      iconBg: 'bg-gradient-to-br from-blue-400 to-blue-600 text-white',
      bgSoft: 'bg-blue-50',
      bgSoftDark: 'dark:bg-blue-950/40',
      hoverBorder: 'hover:border-blue-300',
      hoverBorderDark: 'dark:hover:border-blue-700',
      desc: 'Active patients', route: '/patients',
    },
    {
      label: 'Doctors', value: o.total_doctors, icon: IdentificationIcon,
      iconBg: 'bg-gradient-to-br from-emerald-400 to-emerald-600 text-white',
      bgSoft: 'bg-emerald-50',
      bgSoftDark: 'dark:bg-emerald-950/40',
      hoverBorder: 'hover:border-emerald-300',
      hoverBorderDark: 'dark:hover:border-emerald-700',
      desc: 'On staff', route: '/doctors',
    },
    {
      label: 'Appointments', value: o.total_appointments, icon: CalendarDaysIcon,
      iconBg: 'bg-gradient-to-br from-purple-400 to-purple-600 text-white',
      bgSoft: 'bg-purple-50',
      bgSoftDark: 'dark:bg-purple-950/40',
      hoverBorder: 'hover:border-purple-300',
      hoverBorderDark: 'dark:hover:border-purple-700',
      desc: 'All time', route: '/appointments',
    },
    {
      label: 'Encounters', value: o.total_encounters, icon: ClipboardDocumentListIcon,
      iconBg: 'bg-gradient-to-br from-orange-400 to-orange-600 text-white',
      bgSoft: 'bg-orange-50',
      bgSoftDark: 'dark:bg-orange-950/40',
      hoverBorder: 'hover:border-orange-300',
      hoverBorderDark: 'dark:hover:border-orange-700',
      desc: 'Consultations', route: '/encounters',
    },
  ]
})

const getRankStyle = (idx) => {
  const styles = [
    'bg-gradient-to-br from-yellow-300 via-amber-400 to-orange-500 text-white shadow-md shadow-amber-200 dark:shadow-amber-900/40',
    'bg-gradient-to-br from-slate-200 via-slate-300 to-slate-400 text-white shadow-md shadow-slate-200 dark:shadow-slate-700/40',
    'bg-gradient-to-br from-orange-300 via-orange-500 to-orange-700 text-white shadow-md shadow-orange-200 dark:shadow-orange-900/40',
  ]
  return styles[idx] || 'bg-gradient-to-br from-slate-100 to-slate-200 dark:from-slate-700 dark:to-slate-800 text-slate-700 dark:text-slate-200'
}

const getDocPercent = (doc, idx) => {
  if (!metrics.value?.top_doctors?.length) return 0
  const max = Math.max(...metrics.value.top_doctors.map(d => d.appointment_count))
  return max > 0 ? (doc.appointment_count / max) * 100 : 0
}

function formatNum(val) {
  if (!val) return '0'
  return Number(val).toLocaleString('en-IN')
}

async function refresh() {
  loading.value = true
  try {
    await Promise.all([
      dashboardStore.fetchMetrics(),
      departmentStore.fetchAll(),
      prescriptionStore.fetchAll(),
      labTestStore.fetchAll(),
    ])
  } finally {
    loading.value = false
  }
}

let timeInterval = null

onMounted(() => {
  refresh()
  timeInterval = setInterval(() => {
    currentTime.value = dayjs().format('HH:mm')
  }, 60000)
})

onUnmounted(() => {
  if (timeInterval) clearInterval(timeInterval)
})
</script>

<style scoped>
/* Dashboard entry animation */
.dash-root > * {
  animation: dashFadeUp 0.5s ease-out both;
}

.dash-stagger {
  animation-fill-mode: both;
}

.dash-root > *:nth-child(1) { animation-delay: 0ms; }
.dash-root > *:nth-child(2) { animation-delay: 60ms; }
.dash-root > *:nth-child(3) { animation-delay: 120ms; }
.dash-root > *:nth-child(4) { animation-delay: 180ms; }
.dash-root > *:nth-child(5) { animation-delay: 240ms; }
.dash-root > *:nth-child(6) { animation-delay: 300ms; }
.dash-root > *:nth-child(7) { animation-delay: 360ms; }
.dash-root > *:nth-child(8) { animation-delay: 420ms; }

@keyframes dashFadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}

.dash-kpi,
.dash-dept,
.dash-activity,
.dash-card {
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
  will-change: transform;
}

.tabular-nums {
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum";
}

@keyframes ping {
  75%, 100% { transform: scale(2); opacity: 0; }
}

@media (prefers-reduced-motion: reduce) {
  .dash-root > *,
  .dash-kpi,
  .dash-dept,
  .dash-activity,
  .dash-card {
    animation: none !important;
    transition: none !important;
  }
}
</style>
