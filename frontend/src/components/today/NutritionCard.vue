<script setup lang="ts">
import { computed } from 'vue'
import type { Meal, Today } from '../../api/types'
import { formatNumber } from '../../lib/dates'
import ProgressBar from '../charts/ProgressBar.vue'
import AppIcon from '../ui/AppIcon.vue'

const props = defineProps<{ nutrition: Today['nutrition'] }>()
const emit = defineEmits<{ open: []; eat: [meal: Meal]; water: [glasses: number] }>()

const n = computed(() => props.nutrition)
const next = computed(() => n.value.meals.find((m) => m.status === 'planned') ?? null)
const drops = computed(() => Array.from({ length: Math.min(12, Math.max(n.value.water_target, n.value.water_glasses)) }, (_, i) => i < n.value.water_glasses))
const slotName = (slot: string) => slot[0]!.toUpperCase() + slot.slice(1)
</script>

<template>
  <section class="card nutrition">
    <button type="button" class="head" aria-label="Nutrition: open meals and plan" @click="emit('open')">
      <span class="pillar-label" style="color: var(--nut-ink)"><AppIcon name="nutrition" :size="16" />Nutrition</span>
      <h2>Nourish</h2>
    </button>

    <div class="totals num">
      <div class="total">
        <span class="value">{{ formatNumber(n.calories) }} <span class="of">/ {{ formatNumber(n.calories_target) }} kcal</span></span>
        <ProgressBar :value="n.calories / n.calories_target" color="var(--nut)" />
      </div>
      <div class="total">
        <span class="value">{{ n.protein_g }} <span class="of">/ {{ n.protein_target }} g protein</span></span>
        <ProgressBar :value="n.protein_target ? n.protein_g / n.protein_target : 0" color="var(--nut)" />
      </div>
    </div>

    <Transition name="fade" mode="out-in">
    <div :key="next?.id ?? 'none'" class="row">
      <template v-if="next">
        <div class="meal">
          <span class="muted small">Up next · planned {{ next.slot }}</span>
          <span class="name num">{{ next.name }} · {{ next.calories }} kcal</span>
        </div>
        <button type="button" class="icon-btn check" :aria-label="`Mark ${next.name} as eaten`" @click="emit('eat', next)">
          <AppIcon name="check" :stroke="2.6" />
        </button>
      </template>
      <template v-else>
        <div class="meal">
          <span class="muted small">{{ n.meals.length ? `${n.meals.length} logged today` : 'No meals yet' }}</span>
          <span class="name">{{ n.meals.length ? `Last: ${slotName(n.meals[n.meals.length - 1]!.slot)}` : 'Log or plan a meal' }}</span>
        </div>
        <button type="button" class="icon-btn" aria-label="Log or plan a meal" @click="emit('open')">
          <AppIcon name="plus" />
        </button>
      </template>
    </div>
    </Transition>

    <div class="row">
      <div class="drops" role="img" :aria-label="`${n.water_glasses} of ${n.water_target} glasses of water`">
        <AppIcon v-for="(full, i) in drops" :key="i" name="drop" :size="17" :stroke="1.8" :fill="full ? 'var(--nut)' : 'none'" class="drop" />
      </div>
      <span class="count muted num">{{ n.water_glasses }} / {{ n.water_target }}</span>
      <button type="button" class="icon-btn" :disabled="n.water_glasses === 0" aria-label="Remove a glass of water" @click="emit('water', n.water_glasses - 1)">
        <AppIcon name="minus" />
      </button>
      <button type="button" class="icon-btn" :disabled="n.water_glasses >= 40" aria-label="Add a glass of water" @click="emit('water', n.water_glasses + 1)">
        <AppIcon name="plus" />
      </button>
    </div>
  </section>
</template>

<style scoped>
.nutrition {
  gap: 12px;
}
.head {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  padding: 0;
  border: 0;
  background: none;
  text-align: left;
}
h2 {
  font-size: 20px;
}
.totals {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
.total {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.value {
  font-size: 15px;
  font-weight: 700;
}
.of {
  font-size: 13px;
  font-weight: 400;
  color: var(--muted);
}
.row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--line);
}
.meal {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.small {
  font-size: 12px;
}
.name {
  font-size: 14px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.check {
  background: transparent;
  border: 1px solid var(--line);
  color: var(--sage-ink);
}
.drop {
  transition:
    fill 220ms var(--ease),
    transform 220ms var(--ease-out);
}
.drops {
  display: flex;
  flex-wrap: wrap;
  gap: 3px;
  color: var(--nut);
}
.count {
  flex: 1;
  font-size: 13px;
}
</style>
