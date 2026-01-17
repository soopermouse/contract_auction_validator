<template>
  <div class="max-w-4xl mx-auto p-6 bg-white rounded-lg shadow-md">
    <h2 class="text-2xl font-bold mb-6 text-gray-800">Create New Contract</h2>

    <form @submit.prevent="submitContract" class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Contract Title *
          </label>
          <input
            v-model="contract.title"
            type="text"
            required
            class="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Reference Number *
          </label>
          <input
            v-model="contract.reference_number"
            type="text"
            required
            class="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
        </div>
      </div>

      <div>
        <h3 class="text-lg font-semibold mb-4 text-gray-700">Template Configuration</h3>

        <div class="mb-4">
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Template Format
          </label>
          <select
            v-model="contract.template_format"
            class="w-full px-4 py-2 border border-gray-300 rounded-md"
          >
            <option value="JSON">JSON</option>
            <option value="XML">XML</option>
            <option value="CSV">CSV</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Required Fields (comma separated)
          </label>
          <input
            v-model="requiredFieldsInput"
            type="text"
            placeholder="company_name, total_cost, timeline_days"
            class="w-full px-4 py-2 border border-gray-300 rounded-md"
          >
        </div>
      </div>

      <div>
        <h3 class="text-lg font-semibold mb-4 text-gray-700">Requirements</h3>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              Desired Timeline (Days) *
            </label>
            <input
              v-model.number="contract.desired_timeline_days"
              type="number"
              required
              class="w-full px-4 py-2 border border-gray-300 rounded-md"
            >
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              Max Budget *
            </label>
            <input
              v-model.number="contract.max_budget"
              type="number"
              step="0.01"
              required
              class="w-full px-4 py-2 border border-gray-300 rounded-md"
            >
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              Minimum Guarantee (Months) *
            </label>
            <input
              v-model.number="contract.min_guarantee_period_months"
              type="number"
              required
              class="w-full px-4 py-2 border border-gray-300 rounded-md"
            >
          </div>
        </div>

        <div class="mb-4">
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Required Features (one per line)
          </label>
          <textarea
            v-model="requiredFeaturesInput"
            rows="3"
            class="w-full px-4 py-2 border border-gray-300 rounded-md"
          ></textarea>
        </div>
      </div>

      <div class="pt-4">
        <button
          type="submit"
          :disabled="isSubmitting"
          class="w-full bg-blue-600 text-white py-3 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ isSubmitting ? 'Creating...' : 'Create Contract' }}
        </button>
      </div>
    </form>
  </div>
</template>

<script>
import api from '@/services/api'

export default {
  name: 'ContractForm',
  data() {
    return {
      contract: {
        title: '',
        description: '',
        reference_number: '',
        template_format: 'JSON',
        required_fields: [],
        guidelines: {},
        desired_timeline_days: 30,
        max_budget: 100000,
        min_guarantee_period_months: 12,
        required_features: [],
        optional_features: []
      },
      requiredFieldsInput: '',
      requiredFeaturesInput: '',
      isSubmitting: false
    }
  },
  methods: {
    async submitContract() {
      this.isSubmitting = true

      try {
        this.contract.required_fields = this.requiredFieldsInput
          .split(',')
          .map(field => field.trim())
          .filter(field => field)

        this.contract.required_features = this.requiredFeaturesInput
          .split('\n')
          .map(feature => feature.trim())
          .filter(feature => feature)

        const response = await api.createContract(this.contract)

        this.$emit('contract-created', response.data)
        this.$router.push(`/contracts/${response.data.id}`)

      } catch (error) {
        console.error('Error creating contract:', error)
        alert('Failed to create contract')
      } finally {
        this.isSubmitting = false
      }
    }
  }
}
</script>